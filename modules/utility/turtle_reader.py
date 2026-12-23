# -*- coding: utf-8 -*-
"""Un lettore Turtle piccolo, per i vocabolari SKOS (5.33.0).

Il plugin non porta con sé una libreria RDF e per leggere un vocabolario basta
poco: prefissi, indirizzi, testi con la lingua, ``;`` e ``,``. Nodi anonimi e
collezioni (``[ ]``, ``( )``) non sono previsti: si ferma e dice a che riga.
"""
from __future__ import annotations

import re
from urllib.parse import urljoin

RDF_TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type"


class TurtleError(ValueError):
    pass


class Literal(str):
    """Un testo con la sua lingua (``''`` se non ce l'ha)."""

    def __new__(cls, text, lang=""):
        self = super().__new__(cls, text)
        self.lang = lang
        return self


class Iri(str):
    pass


_NAME = r"[^\W\d_](?:[\w.\-]*[\w\-])?"
_TOKEN = re.compile(r'''
    (?P<skip>[ \t\r\n]+|\#[^\n]*)
  | (?P<iri><[^\x00-\x20<>"{}|^`]*>)
  | (?P<long>"""(?:(?:"|"")?(?:[^"\\]|\\.))*"""|\'\'\'(?:(?:\'|\'\')?(?:[^\'\\]|\\.))*\'\'\')
  | (?P<string>"(?:[^"\\\n\r]|\\.)*"|'(?:[^'\\\n\r]|\\.)*')
  | (?P<directive>@prefix\b|@base\b|(?i:PREFIX|BASE)(?=\s))
  | (?P<lang>@[A-Za-z]+(?:-[A-Za-z0-9]+)*)
  | (?P<type>\^\^)
  | (?P<pname>(?:%s)?:(?:(?:[\w:]|%%[0-9A-Fa-f]{2}|\\[_~.\-!$&'()*+,;=/?\#@%%])
        (?:(?:[\w:.\-]|%%[0-9A-Fa-f]{2}|\\[_~.\-!$&'()*+,;=/?\#@%%])*
           (?:[\w:\-]|%%[0-9A-Fa-f]{2}|\\[_~.\-!$&'()*+,;=/?\#@%%]))?)?)
  | (?P<number>[+-]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?(?<!\.))
  | (?P<word>a(?![\w:])|true\b|false\b)
  | (?P<punct>[;,.])
''' % _NAME, re.X | re.S)

_ESCAPES = {"t": "\t", "b": "\b", "n": "\n", "r": "\r", "f": "\f", '"': '"', "'": "'", "\\": "\\"}
_ESCAPE = re.compile(r"\\(u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8}|.)", re.S)


def _unescape(text):
    def one(m):
        e = m.group(1)
        if e[0] in "uU" and len(e) > 1:
            return chr(int(e[1:], 16))
        if e not in _ESCAPES:
            raise TurtleError("sequenza \\%s non valida" % e)
        return _ESCAPES[e]
    return _ESCAPE.sub(one, text)


def _tokens(text):
    pos, line = 0, 1
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m:
            raise TurtleError("riga %d: «%s» non previsto" % (line, text[pos:pos + 20].split("\n")[0]))
        if m.lastgroup != "skip":
            yield m.lastgroup, m.group(), line
        line += m.group().count("\n")
        pos = m.end()
    yield "end", "", line


class _Parser:
    def __init__(self, text, base):
        self.items = _tokens(text)
        self.prefixes, self.base, self.triples = {}, base, []
        self.next()

    def next(self):
        self.kind, self.value, self.line = next(self.items)

    def fail(self, expected):
        raise TurtleError("riga %d: atteso %s, trovato «%s»" % (
            self.line, expected, self.value or "la fine del file"))

    def punct(self, char):
        if (self.kind, self.value) != ("punct", char):
            self.fail("«%s»" % char)
        self.next()

    def iri(self):
        if self.kind == "iri":
            value = urljoin(self.base, _unescape(self.value[1:-1])) if self.base else _unescape(self.value[1:-1])
        elif self.kind == "pname":
            prefix, local = self.value.split(":", 1)
            if prefix not in self.prefixes:
                raise TurtleError("riga %d: prefisso «%s:» non dichiarato" % (self.line, prefix))
            value = self.prefixes[prefix] + re.sub(r"\\(.)", r"\1", local)
        else:
            self.fail("un indirizzo")
        self.next()
        return Iri(value)

    def object(self):
        if self.kind in ("string", "long"):
            n = 3 if self.kind == "long" else 1
            text, lang = _unescape(self.value[n:-n]), ""
            self.next()
            if self.kind == "lang":
                lang = self.value[1:].lower()
                self.next()
            elif self.kind == "type":
                self.next()
                self.iri()
            return Literal(text, lang)
        if self.kind == "number" or (self.kind == "word" and self.value != "a"):
            value = Literal(self.value)
            self.next()
            return value
        return self.iri()

    def directive(self):
        word, at = self.value.lstrip("@").lower(), self.value.startswith("@")
        self.next()
        if word == "prefix":
            if self.kind != "pname" or not self.value.endswith(":"):
                self.fail("un prefisso")
            name = self.value[:-1]
            self.next()
            self.prefixes[name] = str(self.iri())
        else:
            self.base = str(self.iri())
        if at:
            self.punct(".")

    def run(self):
        while self.kind != "end":
            if self.kind == "directive":
                self.directive()
                continue
            subject = self.iri()
            while True:
                if (self.kind, self.value) == ("word", "a"):
                    predicate = Iri(RDF_TYPE)
                    self.next()
                else:
                    predicate = self.iri()
                while True:
                    self.triples.append((subject, predicate, self.object()))
                    if (self.kind, self.value) != ("punct", ","):
                        break
                    self.next()
                repeated = False
                while (self.kind, self.value) == ("punct", ";"):
                    repeated = True
                    self.next()
                if not repeated or (self.kind, self.value) == ("punct", "."):
                    break
            self.punct(".")
        return self.triples


def read_turtle(text, base=""):
    """[(soggetto, predicato, oggetto)]; oggetto ``Iri`` o ``Literal``."""
    return _Parser(text.lstrip("\ufeff"), base).run()

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CIDOC-CRM mapping for S3DGraphy Extended Matrix
Maps archaeological data to CIDOC-CRM ontology for semantic interoperability
"""

from typing import Dict, List, Any, Optional
import json
import urllib.parse
from datetime import datetime


class CIDOCCRMMapper:
    """
    Maps PyArchInit/Extended Matrix data to CIDOC-CRM classes and properties
    CIDOC-CRM is the standard ontology for cultural heritage documentation
    """

    # Legacy fallback used when ext_libs/s3dgraphy is unavailable or the
    # VocabProvider lookup returns no match. Every key from the original
    # CRM_CLASSES dict is preserved verbatim so existing callers keep
    # working unchanged.
    _LEGACY_CRM_FALLBACK = {
        'stratigraphic_unit': 'E18_Physical_Thing',  # Physical stratigraphic deposit
        'masonry_unit': 'E22_Human-Made_Object',  # Built structure
        'feature_unit': 'E25_Human-Made_Feature',  # Cut, pit, posthole
        'deposit_unit': 'E18_Physical_Thing',  # Natural or cultural deposit
        'structural_unit': 'E22_Human-Made_Object',  # Architectural element
        'virtual_reconstruction': 'D7_Digital_Machine_Event',  # CRMdig for digital reconstruction
        'construction_unit': 'E12_Production',  # Construction activity
        'special_find': 'E19_Physical_Object',  # Archaeological find
        'site': 'E53_Place',  # Archaeological site
        'area': 'E53_Place',  # Excavation area
        'period': 'E4_Period',  # Historical period
        'phase': 'E4_Period'  # Archaeological phase
    }

    @property
    def CRM_CLASSES(self):
        """Lazy proxy: VocabProvider lookup overlaid on a hardcoded fallback.

        Existing call sites such as ``self.CRM_CLASSES.get(node_type, ...)``
        and ``self.CRM_CLASSES[node_type]`` keep working because this returns
        a plain dict.
        """
        try:
            from modules.s3dgraphy.sync import get_vocab_provider
            provider = get_vocab_provider()
            d = dict(self._LEGACY_CRM_FALLBACK)
            for ut in provider.get_unit_types():
                if ut.cidoc_class:
                    key = (ut.s3dgraphy_class or ut.abbreviation or '').lower()
                    if key:
                        d[key] = ut.cidoc_class.replace(' ', '_')
            return d
        except Exception:
            return dict(self._LEGACY_CRM_FALLBACK)

    # CIDOC-CRM property mappings for relationships
    CRM_PROPERTIES = {
        'is_before': 'P120_occurs_before',  # Temporal sequence
        'has_same_time': 'P119_meets_in_time_with',  # Contemporary
        'covers': 'P132_spatiotemporally_overlaps_with',  # Physical overlap
        'cuts': 'P113_removed',  # Cutting relationship
        'fills': 'P53_has_former_or_current_location',  # Fill relationship
        'bonds': 'P46_is_composed_of',  # Structural bond
        'abuts': 'P122_borders_with',  # Physical adjacency
        'equals': 'P130_shows_features_of',  # Same entity
        'generic_connection': 'P69_has_association_with'  # General relationship
    }

    def __init__(self):
        self.namespace = "http://www.cidoc-crm.org/cidoc-crm/"
        self.crmdig_namespace = "http://www.ics.forth.gr/isl/CRMdig/"
        self.pyarchinit_namespace = "http://pyarchinit.org/ontology/"

    def unit_iri(self, node_data: Dict[str, Any]) -> str:
        """The IRI of a unit: ``urn:uuid:<entity_uuid>`` when the record has
        one (StratiGraph task 1.1 — the same id in every export and in every
        database the record travels to), else the node id in pyArchInit's
        namespace, percent-encoded (a site name has spaces)."""
        uid = str(node_data.get('entity_uuid') or '').strip()
        if uid:
            return f"urn:uuid:{uid}"
        return f"{self.pyarchinit_namespace}unit/" + urllib.parse.quote(
            str(node_data.get('node_id', '')), safe='')

    def map_node_to_cidoc(self, node_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map a stratigraphic unit node to CIDOC-CRM

        Args:
            node_data: Node data from Extended Matrix

        Returns:
            CIDOC-CRM mapped entity
        """
        node_type = node_data.get('node_type', 'stratigraphic_unit')
        crm_class = self.CRM_CLASSES.get(node_type, 'E18_Physical_Thing')

        # Build CIDOC-CRM entity
        crm_entity = {
            '@context': {
                'crm': self.namespace,
                'crmdig': self.crmdig_namespace,
                'pyarchinit': self.pyarchinit_namespace
            },
            '@id': self.unit_iri(node_data),
            '@type': f"crm:{crm_class}",
            'crm:P1_is_identified_by': [{
                '@type': 'crm:E42_Identifier',
                'crm:P2_has_type': 'Stratigraphic Unit Number',
                'crm:P190_has_symbolic_content': node_data.get('us', '')
            }],
            # a list: the interpretative definition is appended below
            'crm:P3_has_note': [node_data.get('description', '')],
            'crm:P55_has_current_location': {
                '@type': 'crm:E53_Place',
                'crm:P87_is_identified_by': f"{node_data.get('sito', '')} - {node_data.get('area', '')}"
            }
        }

        if node_data.get('entity_uuid'):
            crm_entity['crm:P1_is_identified_by'].append({
                '@type': 'crm:E42_Identifier',
                'crm:P2_has_type': 'UUID',
                'crm:P190_has_symbolic_content': str(node_data['entity_uuid'])
            })

        # Add temporal information if available
        if node_data.get('periodo') or node_data.get('fase'):
            crm_entity['crm:P10_falls_within'] = {
                '@type': 'crm:E4_Period',
                'crm:P1_is_identified_by': node_data.get('periodo', ''),
                'crm:P9_consists_of': node_data.get('fase', '')
            }

        # Add dating if available
        if node_data.get('datazione'):
            crm_entity['crm:P4_has_time-span'] = {
                '@type': 'crm:E52_Time-Span',
                'crm:P82_at_some_time_within': node_data.get('datazione', '')
            }

        # Special handling for virtual reconstructions
        if node_type == 'virtual_reconstruction':
            crm_entity['@type'] = f"crmdig:{self.CRM_CLASSES[node_type]}"
            crm_entity['crmdig:L11_had_output'] = {
                '@type': 'crmdig:D9_Data_Object',
                'crm:P2_has_type': 'Virtual Reconstruction',
                'confidence_level': node_data.get('confidence_level', 'medium'),
                'based_on': node_data.get('based_on', [])
            }

        # Add type-specific properties
        if node_data.get('d_stratigrafica'):
            crm_entity['crm:P2_has_type'] = {
                '@value': node_data.get('d_stratigrafica'),
                '@language': 'it'
            }

        if node_data.get('d_interpretativa'):
            crm_entity['crm:P3_has_note'].append({
                '@type': 'Interpretative Definition',
                '@value': node_data.get('d_interpretativa'),
                '@language': 'it'
            })

        return crm_entity

    def map_edge_to_cidoc(self, edge_data: Dict[str, Any],
                          iris: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Map a relationship edge to CIDOC-CRM property

        Args:
            edge_data: Edge data from Extended Matrix

        Returns:
            CIDOC-CRM mapped property
        """
        edge_type = edge_data.get('edge_type', 'generic_connection')
        crm_property = self.CRM_PROPERTIES.get(edge_type, 'P69_has_association_with')

        crm_relationship = {
            '@id': f"{self.pyarchinit_namespace}relationship/{edge_data.get('edge_id', '')}",
            '@type': f"crm:{crm_property}",
            'crm:P14_carried_out_by': self._end(edge_data.get('edge_source', ''), iris),
            'crm:P15_was_influenced_by': self._end(edge_data.get('edge_target', ''), iris),
            'relationship_type': edge_type
        }

        # Add Allen temporal relations for stratigraphic relationships
        if edge_type in ['is_before', 'has_same_time']:
            crm_relationship['allen_relation'] = self._get_allen_relation(edge_type)

        return crm_relationship

    def _end(self, node_id: Any, iris: Optional[Dict[str, str]]) -> Any:
        """An edge end as a reference to its unit when the unit is known."""
        if iris and str(node_id) in iris:
            return {'@id': iris[str(node_id)]}
        return node_id

    def _get_allen_relation(self, edge_type: str) -> str:
        """
        Map to Allen temporal relations for formal temporal reasoning
        """
        allen_mapping = {
            'is_before': 'before',
            'has_same_time': 'equals',
            'covers': 'overlaps',
            'cuts': 'during',
            'fills': 'meets',
            'contemporaneo a': 'equals'
        }
        return allen_mapping.get(edge_type, 'related')

    def export_to_cidoc_jsonld(self, graph_data: Dict[str, Any], filepath: str) -> bool:
        """
        Export Extended Matrix graph to CIDOC-CRM JSON-LD format

        Args:
            graph_data: Extended Matrix graph data
            filepath: Output file path

        Returns:
            True if successful
        """
        try:
            # Build JSON-LD document
            jsonld_doc = {
                '@context': {
                    'crm': self.namespace,
                    'crmdig': self.crmdig_namespace,
                    'pyarchinit': self.pyarchinit_namespace,
                    'xsd': 'http://www.w3.org/2001/XMLSchema#',
                    'rdfs': 'http://www.w3.org/2000/01/rdf-schema#'
                },
                '@graph': []
            }

            # Add site/excavation as main activity
            site_entity = {
                '@id': f"{self.pyarchinit_namespace}excavation/{graph_data.get('graph_id', '')}",
                '@type': 'crm:E7_Activity',
                'crm:P2_has_type': 'Archaeological Excavation',
                'crm:P1_is_identified_by': graph_data.get('name', ''),
                'crm:P3_has_note': graph_data.get('description', ''),
                'crm:P9_consists_of': []  # Will contain units
            }

            # Map nodes
            iris = {str(n.get('node_id', '')): self.unit_iri(n) for n in graph_data.get('nodes', [])}
            for node in graph_data.get('nodes', []):
                crm_node = self.map_node_to_cidoc(node)
                jsonld_doc['@graph'].append(crm_node)
                site_entity['crm:P9_consists_of'].append({'@id': crm_node['@id']})

            # Map edges
            for edge in graph_data.get('edges', []):
                crm_edge = self.map_edge_to_cidoc(edge, iris)
                jsonld_doc['@graph'].append(crm_edge)

            # Add site entity
            jsonld_doc['@graph'].insert(0, site_entity)

            # Add metadata
            jsonld_doc['@graph'].append({
                '@id': f"{self.pyarchinit_namespace}metadata",
                '@type': 'crm:E73_Information_Object',
                'crm:P102_has_title': 'PyArchInit Extended Matrix CIDOC-CRM Export',
                'crm:P94_has_created': datetime.now().isoformat(),
                'crm:P70_documents': {'@id': site_entity['@id']}
            })

            # Write to file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(jsonld_doc, f, indent=2, ensure_ascii=False)

            return True

        except Exception as e:
            print(f"Error exporting to CIDOC-CRM: {str(e)}")
            return False

    def export_to_rdf_turtle(self, graph_data: Dict[str, Any], filepath: str) -> bool:
        """
        Export to RDF Turtle format for triple stores

        Args:
            graph_data: Extended Matrix graph data
            filepath: Output file path

        Returns:
            True if successful
        """
        try:
            lines = []

            # Add prefixes
            lines.append(f"@prefix crm: <{self.namespace}> .")
            lines.append(f"@prefix crmdig: <{self.crmdig_namespace}> .")
            lines.append(f"@prefix pyarchinit: <{self.pyarchinit_namespace}> .")
            lines.append("@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .")
            lines.append("@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n")

            def lit(value):
                # a Turtle string literal: backslash, quotes and line breaks escaped
                text = str(value).replace('\\', '\\\\').replace('"', '\\"')
                return '"' + text.replace('\n', '\\n').replace('\r', '\\r') + '"'

            # full IRIs: a site name has spaces, which a prefixed name cannot hold
            iris = {str(n.get('node_id', '')): self.unit_iri(n) for n in graph_data.get('nodes', [])}

            # Add nodes as RDF triples
            for node in graph_data.get('nodes', []):
                node_uri = f"<{iris[str(node.get('node_id', ''))]}>"
                node_type = self.CRM_CLASSES.get(node.get('node_type', ''), 'E18_Physical_Thing')

                lines.append(f"{node_uri} a crm:{node_type} ;")
                lines.append(f'    rdfs:label {lit(node.get("name", ""))} ;')

                if node.get('description'):
                    lines.append(f'    crm:P3_has_note {lit(node.get("description", ""))} ;')

                if node.get('us'):
                    lines.append(f'    crm:P1_is_identified_by {lit(node.get("us", ""))} ;')

                if node.get('entity_uuid'):
                    lines.append(f'    crm:P1_is_identified_by {lit(node.get("entity_uuid"))} ;')

                place = urllib.parse.quote(f'{node.get("sito", "")}_{node.get("area", "")}', safe='')
                lines.append(f'    crm:P55_has_current_location <{self.pyarchinit_namespace}place/{place}> .')
                lines.append("")

            # Add edges as RDF triples
            for edge in graph_data.get('edges', []):
                def end(nid):
                    return iris.get(str(nid)) or (f"{self.pyarchinit_namespace}unit/"
                                                  + urllib.parse.quote(str(nid), safe=''))
                source = f"<{end(edge.get('edge_source', ''))}>"
                target = f"<{end(edge.get('edge_target', ''))}>"
                prop = self.CRM_PROPERTIES.get(edge.get('edge_type', ''), 'P69_has_association_with')

                lines.append(f"{source} crm:{prop} {target} .")

            # Write to file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines))

            return True

        except Exception as e:
            print(f"Error exporting to RDF Turtle: {str(e)}")
            return False
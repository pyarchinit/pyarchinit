# Tutorial 36: Exportação Extended Matrix e Bridge s3dgraphy

## Introdução

A partir da versão **5.2.0-alpha** o PyArchInit integra um **bridge bidirecional** com a biblioteca **s3dgraphy** (modelo de dados Extended Matrix de Emanuel Demetrescu). O bridge permite:

- **Exportar** o diagrama estratigráfico como Extended Matrix em **em.json**, o formato que o EMStudio abre (a antiga exportação GraphML está retirada)
- **Reimportar** alterações feitas no yEd (movimentos de UE entre períodos/grupos) atualizando a base SQL
- **Anexar paradata** (Author / License / Embargo) a nível de sítio
- **Agrupar** UE por dimensão (struttura, area, attivita, settore, ambient, saggio, quad_par ou grupos ad-hoc)

Tag atual: `narrativa-3d-rifiniture-5.13.133-alpha` (2026-10-17).

---

## 1. Requisitos

- Base de dados SQLite/Spatialite **ou PostgreSQL/PostGIS**: a exportação para em.json é a mesma nos dois motores (a ligação é a do projeto; `export_site` aceita `sqlite://` e `postgresql://`)
- **Migração Phase 1 node_uuid** aplicada automaticamente ao abrir o DB
- **EMStudio** para abrir o em.json (instala-se a partir de **Extended Matrix → Installa EMStudio…**), ou o painel **Vedi la matrice…** dentro do QGIS, que não precisa de mais nada. O **yEd** (https://www.yworks.com/products/yed) só é preciso se importares ficheiros GraphML desenhados lá (§5)

> ⚠️ Para DB pre-5.2.0-alpha a migração pode requerer reiniciar o QGIS.

---

## 2. Exportar Extended Matrix (botão verde)

### 2.1 Abrir o diálogo

1. Abre a **Ficha UE** do sítio desejado
2. Clica no botão verde **"Esporta Extended Matrix"** (debaixo do tab Rapporti)

### 2.2 Aba "Export"

A janela diz em cima para que serve cada formato. Contém:

- **Formati** (Formatos): **DOT (Graphviz) — matrice di Harris** e **em.json (Extended Matrix, per EMStudio)**, marcados de início, mais **Matrice per fasi** (matriz por fases, análise cronológica), opcional. O GraphML já não se exporta: o JSON desta janela **é o em.json**, o mesmo ficheiro que o menu **Extended Matrix → Esporta sito in em.json…** produz — mesmo projetor, mesma simbologia.
- **Opzioni** (Opções): **Controlla la sequenza stratigrafica e segnala i problemi** (verificar a sequência estratigráfica e assinalar os problemas). É a única opção que resta, e agora é realmente lida: sem a marca, a verificação não se faz. As duas caixas antigas que falavam ao yEd (sugestões de auto-layout, cores por período) foram-se com a exportação GraphML.
- **Extended Matrix**: quatro botões ao lado da exportação — **Apri in EMStudio** e **Vedi la matrice** (ambos acendem depois de uma exportação em.json bem sucedida; o segundo desenha a matriz dentro do QGIS, sem EMStudio), **Consegna alla stanza…** e **Apri la stanza**. São as mesmas entradas do menu pyArchInit, à mão.

Ao premir **Esporta** é pedida a **pasta de destino**.

Autores, licenças, embargos e grupos gerem-se na janela **"Manage paradata"** (§3).

### 2.2.1 Sondagens: um único grafo para todo o sítio

A partir da versão **5.13.109-alpha**, o em.json leva **um único grafo**, com as unidades de todas as sondagens: não há nada a escolher. A janela «Esporta Extended Matrix» já não tem o grupo «Saggi» (sondagens), e as entradas de menu **Esporta sito in em.json…** e **Vedi la matrice…** só pedem o sítio.

A sondagem é o campo **Saggio** da ficha UE: continua a ser um campo como os outros, que se pode usar como dimensão para agrupar as unidades (`saggio`, §4) e que entra no *briefing* da narrativa (§10.4), mas já não divide o ficheiro. Um ficheiro exportado com as versões anteriores (até à 5.13.108-alpha), com um grafo por sondagem, ainda se abre no painel da matriz (§10.8).

### 2.3 Clica em "Esporta"

Os ficheiros que nascem, conforme os formatos marcados:
- `<sítio>.em.json` — Extended Matrix, para abrir no EMStudio ou entregar a uma sala
- `Extended_Matrix_<sítio>[_<area>].dot` — Graphviz DOT, para a matriz de Harris clássica
- `Extended_Matrix_<sítio>[_<area>]_phased.json` — vista por época

> **Os lugares viajam no em.json.** O lugar do sítio, a cadeia toponímica e os grupos de áreas, setores, sondagens e divisões saem juntamente com as unidades, ligados por arestas `is_in_location` (§4).

O resumo final lista os ficheiros e, para o em.json, **quantos nós e quantas arestas** saíram, com os avisos que houver.

> **Desde a 5.13.122-alpha o em.json sai mais limpo.** Cada unidade tem **uma só** aresta para a época em que nasce (antes tinha duas iguais: a biblioteca acrescentava a sua depois de já ter voltado a ligar a do importador); a **descrição** do nó é a definição estratigráfica ou, se estiver vazia, a descrição da ficha (antes saía a palavra «None»); o grafo tem um **nome**, o do sítio (antes o EMStudio abria-o como «Untitled»); uma unidade que sobrevive até uma época mais recente tem a aresta `survive_in_epoch` para **cada** época intermédia, e não só para a última. Para um sítio que vem de um em.json do EMStudio, vê também §5.0, «O em.json fica memorizado».

> **O GraphML já não se exporta**: a matriz vê-se e valida-se no EMStudio, que lê em.json. As linhas temporais (swimlanes) do antigo GraphML foram-se com ele. O GraphML sobrevive apenas à **entrada**, para os ficheiros desenhados no yEd (§5).

---

## 3. Diálogo "Manage paradata" (4 abas)

### 3.1 Acesso
Clica no botão **"Manage paradata"** na ficha UE (ao lado do botão verde Export).

### 3.2 As 4 abas

| Aba | Conteúdo | Ficheiro gerado |
|---|---|---|
| **Authors** | Adicionar autores (nome + ORCID + papel) | `paradata_<sítio>.graphml` |
| **Licenses** | Licença do dataset (ex. CC-BY-NC-4.0 + URL) | idem |
| **Embargoes** | Datas de embargo + motivo | idem |
| **Groups** | Grupos ad-hoc (nome + seleção UE membros) | `groups_<sítio>.graphml` |

Os ficheiros são guardados ao lado do DB SQLite e são **versionáveis em Git**.

---

## 4. Dimensões e tipos de grupo no em.json

O em.json que o pyArchInit exporta traz os **grupos de lugar** (`LocationNodeGroup`) da ficha UE, distinguidos pelo tipo `kind`: `toponym`, a cadeia nazione → regione → provincia → comune e o lugar do sítio (§4.1); `study`, as **áreas**, os **setores** e as **sondagens**; `functional`, as **divisões**. Cada unidade está ligada aos grupos em que se encontra por arestas `is_in_location`; o identificador do grupo diz o campo de que nasce (por exemplo `loc::area::study::1`). O ficheiro não traz cores: decide-as quem o lê, o EMStudio com o seu estilo e o painel da matriz no QGIS com as regras visuais da biblioteca s3dgraphy. A antiga exportação GraphML coloria os grupos por dimensão: essa paleta foi retirada com ela. A biblioteca sabe também agrupar por **estrutura**, **atividade**, **quadrado** e por grupos ad-hoc, com uma pertença primária e as outras secundárias (`is_primary`): o pyArchInit hoje não o pede, e no ficheiro esse atributo aparece só nas arestas da cadeia toponímica, sempre falso.

### 4.1 Cadeia toponímica (5.6.0-alpha)

Os campos `site_table.{nazione, regione, provincia, comune}` são emitidos automaticamente como uma cadeia recursiva de `LocationNodeGroup(kind="toponym")` (parent: nazione → regione → provincia → comune). Os níveis administrativos vazios são saltados sem quebrar a cadeia. Uma desduplicação cross-sítio garante que a mesma `comune` presente em 2 sítios se torne **um único nó partilhado** no em.json.

---

## 4.2 Pertença multidimensional (5.6.0-alpha)

Uma unidade pode estar em vários grupos ao mesmo tempo — uma área, um setor, uma sondagem, uma divisão, além do lugar do sítio — e no ficheiro tem uma aresta `is_in_location` para cada um, todas em pé de igualdade. Exemplo: uma UE com `area=1`, `settore=1` e `ambient=Ambiente 3` tem três arestas, para «1» (área, `study`), «1» (setor, `study`) e «Ambiente 3» (`functional`), mais a que vai para o lugar do sítio, de onde sobe a cadeia toponímica. A distinção entre pertença primária e secundária (`is_primary`, com `struttura` em primeiro lugar e `toponym` nunca primário) é do modelo da biblioteca, para quem lhe pede os grupos por dimensão: no em.json do pyArchInit não existe.

---

## 5. Round-trip (aba Import)

> **O que se pode importar**: a aba Import lê agora também **em.json** — o do EMStudio ou o do nó StratiGraph — e escolhe o leitor pela extensão do ficheiro; um `.graphml` do yEd continua a ser aceite para os ficheiros de antes. O procedimento abaixo, mover UE entre grupos, diz respeito à via yEd/GraphML.

### 5.0 Importar um em.json do EMStudio (mesmo com a base de dados vazia)

Um em.json escrito pelo **EMStudio** (e não pelo pyArchInit) importa-se para a base de dados do pyArchInit **mesmo quando a base de dados está vazia** (desde a 5.13.121-alpha): o sítio, os períodos, as fichas, as relações e os media nascem do ficheiro, sem ser preciso criar primeiro nenhum sítio.

1. Abre o menu **Plugins → pyArchInit - Archaeological GIS Tools** e escolhe a entrada **Extended Matrix → Importa em.json…** (Importar em.json): a janela do Extended Matrix abre-se logo na aba **Import**, mesmo que a base de dados não tenha nenhum sítio. A partir da ficha UE chega-se ao mesmo ponto: o botão verde **Esporta Extended Matrix**, sem um sítio escolhido, abre a mesma janela na aba Import em vez de parar (a **exportação**, em contrapartida, continua a pedir um sítio).
2. Clica em **Browse…** e escolhe o em.json.
3. Verifica o **Sito target:** (sítio de destino). Se estiver vazio — o caso de uma base de dados sem sítios —, é proposto o nome do grafo escrito no em.json (por exemplo «Temple») ou, se faltar, o nome do ficheiro sem «.em.json»; pode ser modificado. Se o campo já mostrar um sítio (com uma base de dados que os tenha: o da ficha UE de onde partiste ou, a partir do menu, o primeiro por ordem alfabética), não é proposto nenhum nome: escreve o nome do sítio novo ou escolhe aquele em que queres importar. Em baixo há duas caixas, assinaladas por predefinição: **Crea periodi mancanti se assenti** (Criar os períodos em falta — se retirares a marca e o sítio ainda não tiver os períodos do ficheiro, a importação é interrompida com o erro «MissingEpochError») e **Importa anche i media citati (immagini, video, 3D, documenti)** (Importar também os media citados — imagens, vídeos, 3D, documentos). Em baixo está o campo **Cartella dei file** (Pasta dos ficheiros), facultativo, com o botão **Sfoglia…** (Procurar…): serve quando o em.json foi copiado sozinho, longe dos ficheiros que cita — indica a pasta do projeto do EMStudio (a que contém `EM/`, `DosCo`, `proxies`, `RB`…).
4. Clica em **Anteprima** (Pré-visualização): não escreve nada e diz quantas fichas são novas, atualizadas e inalteradas, quantos períodos são novos e, em lista, quantas fichas de que tipo, quantos nós do ficheiro não se tornam fichas e quantas unidades têm o seu **proxy 3D** (desde a 5.13.124-alpha; para o TempluMare «65 unità su 112 hanno il loro proxy 3D.»: as mesmas 65 que o EMStudio mostra, o qual conta 114 unidades porque inclui também os 2 nós de continuidade).
5. Clica em **Applica** (Aplicar; fica ativo depois da pré-visualização): importa e mostra o mesmo resumo, mais o dos media.

O que acontece, em resumo:

- **O que se torna ficha.** Só as unidades cujo tipo o pyArchInit conhece (US, USM, USD, USVs, USVn, serUSVn, SF, VSF, RSF, USN, USNt…) e os paradata: propriedades (`property`), extratores (`Extractor`), combinadores (`Combinar`) e documentos (`DOC`). Os recursos, ficheiros, modelos 3D, formas semânticas, processos do gémeo digital, grupos, épocas e a narrativa **não** se tornam fichas: antes da 5.13.121-alpha tornavam-se todos «US».
- **Os nomes (campo US).** O nome do nó sem o prefixo do tipo: USV105 → 105, D.05 → 05, D.05.02 → 05.02. As propriedades que têm o mesmo nome (por exemplo «height», que aparece em muitas unidades) recebem entre parênteses o nome da unidade a que pertencem: «height (105)». Se dois tipos diferentes dessem o mesmo número — o combinador «C.10» e o documento «D.10», a US «SU002» e a USD «USD002» —, o tipo mais forte (a US, depois as outras unidades, depois os documentos, os extratores e os combinadores) mantém o número e o outro mantém o nome completo do EMStudio («C.10», «USD002»), para que as relações não se confundam.
- **As relações.** Entre duas US/USM são as habituais do pyArchInit («Copre» (cobre), «Taglia» (corta)…), e a relação «vem depois de» (`is_after`: a unidade é mais recente do que a outra, sem dizer que lhe toca) escreve-se com a seta `>` (`A > B`: A é mais recente do que B), entre duas US como entre todos os outros tipos: até à 5.13.130-alpha, entre duas US passava a ser «Copre» (cobre), um contacto físico que o ficheiro não diz, e a exportação voltava a convertê-lo em `overlies` (os nove `is_after` de TempluMare). Entre unidades de tipos diferentes as relações físicas escrevem-se por extenso («Taglia», «Si appoggia a» (encosta-se a)), e a cadeia dos paradata — unidade → propriedade → extrator ou combinador → documento, e o achado «parte de» um achado virtual — com `>>`. Os períodos, as atividades, os grupos e os recursos não são relações. Ao exportar, estes sinais voltam a ser as arestas do Extended Matrix (`is_after`, `has_property`, `has_data_provenance`, `extracted_from`, `combines`, `is_part_of`). Cada relação é escrita em **ambas** as fichas, invertida na segunda — «Copre»/«Coperto da» (cobre/coberto por), «Taglia»/«Tagliato da» (corta/cortado por), `>`/`<`, `>>`/`<<` —, como exige a verificação das relações da ficha UE; uma ficha sem relações tem a lista vazia, e não o campo vazio. Antes da 5.13.125-alpha a verificação dava «malformed node or string: None» e «Rapporto reciproco non trovato» (relação recíproca não encontrada).
- **Atividade e descrição.** A atividade do nó (o grupo ActivityNodeGroup) vai para o campo **Atividade** da ficha; a descrição do nó, para o campo **Descrição**.
- **Periodização.** As épocas do EMStudio, que só têm nome e datas, são localizadas pelo nome na periodização do sítio; as que lá não estão tornam-se períodos novos, do mais antigo, numerados a seguir ao último período do sítio, na fase 1, com as datas de início e de fim e o nome como datação alargada. Cada unidade toma o período e a fase iniciais da época em que nasce, e os finais da última época em que sobrevive (ou iguais aos iniciais). Os períodos sem **código de período** recebem-no em sequência, 1, 2, 3…, por ordem de período e fase; cada unidade toma a **datação** do seu período inicial e o **código de período** como o escreve «Crea codice periodo» (Criar código de período) — por exemplo 1/2/3 para uma unidade que vive do período 1 ao 3 —, se ainda não os tem (desde a 5.13.125-alpha).
- **Ficha do sítio.** Se o sítio não existir, é criado. A **definição** é o bem cultural de que fala o estudo, se o em.json o declarar, caso contrário o nome do grafo (para o TempluMare «Temple»); **nação, região, província e município** vêm da cadeia de lugares do em.json, quando existe. Os cinco acabam também no **tesauro** (ficha do sítio, códigos 1.1–1.5), do qual a ficha do sítio os lê. A descrição é tirada do grafo: nome, código, autores e posição (EPSG e origem). Se o sítio já existir, só se preenche o que está vazio, e a definição «Extended Matrix», escrita pelas versões anteriores à 5.13.125-alpha, é substituída.
- **Media.** Seguindo as ligações do em.json — ficha → recurso → ficheiro, ficha → modelo 3D → recurso → ficheiro, e o url do documento ou do extrator —, os ficheiros citados tornam-se media da ficha. Procuram-se como os procura o EMStudio: na pasta do em.json e na árvore do seu projeto EM (`EM/`, `EM/DosCo`, `EM/proxies`, `RB`, `RM`, `SB`), mais a pasta do campo **Cartella dei file**, se a indicaste. Contam as imagens, os vídeos, os modelos 3D (também **GLB** e **GLTF**) e os documentos (**PDF, Word, Excel, ODT, ODS, RTF, CSV, TXT**). O media aponta para o **ficheiro original**, como os acrescentados a partir da ficha; a miniatura e a cópia vão para as pastas **Thumbnail path** e **Image resize** da configuração (tutorial 01): os modelos 3D têm a sua própria vista, os PDF a primeira página e os outros documentos um ícone com o tipo. O **proxy 3D** de uma unidade — no grafo está na sua propriedade «geometry» — vai para a ficha da unidade. Se a propriedade for partilhada por várias unidades — uma USV que herda a geometria da US que completa —, o proxy vai para a unidade que a criou, como no EMStudio (antes da 5.13.124-alpha ia para a primeira unidade encontrada no ficheiro). O resumo diz quantos media são novos e de que tipo, quantos já estavam, quantas miniaturas, quantos ficheiros citados não foram encontrados (com o conselho de indicar a pasta do projeto), quantas cópias estão vazias (marcadores de posição da nuvem, a descarregar de novo), quantas referências externas (web, rede, nuvem) continuam a ser endereços e quais ficheiros não são media (`.blend`, `.mtl`, `.zip`…). Um ficheiro arquivado num bucket que tem também uma cópia no disco (no em.json, vários endereços para o mesmo recurso) é importado a partir da cópia no disco; antes da 5.13.124-alpha continuava a ser uma referência externa. Uma segunda importação não duplica nada. Antes da 5.13.122-alpha os ficheiros eram copiados para a pasta principal do pyArchInit, os GLB não tinham miniatura (e a ficha não os mostrava), os proxies ficavam na propriedade em vez de na unidade, e os PDF ficavam de fora. Desde a 5.13.127-alpha as vistas dos modelos 3D são desenhadas todas juntas num processo Python à parte, fora do QGIS: antes, no macOS, o QGIS fechava-se sozinho ao fechar o resumo da importação.
- **Reimportar.** Importar de novo o mesmo ficheiro não duplica nem os períodos nem as fichas: as que já existem saem como «invariate» (inalteradas) ou «aggiornate» (atualizadas), e onde a base de dados e o ficheiro diferem ganha o ficheiro (o resumo conta-as como «conflitti», conflitos). A pré-visualização conta como «aggiornate» também as fichas a que a importação acrescenta relações, datação ou código de período (antes figuravam como «invariate»). Reimportar o em.json numa base de dados importada antes da 5.13.125-alpha repara-a: definição do sítio, relações nas duas fichas, datação e códigos de período.
- **O em.json fica memorizado.** O pyArchInit guarda nas suas tabelas as unidades, os paradata, as relações e as épocas; tudo o resto do grafo — recursos, ficheiros, modelos, formas semânticas, processos do gémeo digital, grupos de paradata e de atividades, autores, licenças, a narrativa —, juntamente com o título, o **código do estudo** (por exemplo GT16: é o prefixo com que o Blender volta a ligar os proxies), a georreferenciação (EPSG e deslocamentos) e os nomes do EMStudio, fica memorizado na importação (tabela `pyarchinit_em_sources`, uma linha por sítio; ganha a última importação). Na **exportação** do em.json do sítio, tudo isto volta: os nomes originais (SU006, D.07.08, height…) para as fichas que ainda têm o número dado na importação — uma ficha renomeada no pyArchInit mantém o nome novo —, os dados dos nós (por exemplo a propriedade «geometry» com a sua forma, a partir da qual o EMStudio conta os proxies) e os nós que não são fichas, com as suas arestas, ligados às fichas que ainda existem: um ramo que ficou sem ficha (por exemplo a forma de uma propriedade apagada) não volta. As relações, os períodos e as descrições vêm sempre da base de dados. A mensagem do fim da exportação diz quanto voltou, por exemplo «Dall'em.json importato tornano 851 nomi, 1090 nodi e 1969 archi, codice dello studio GT16.» (Do em.json importado voltam 851 nomes, 1090 nós e 1969 arestas, código do estudo GT16). Testado no TempluMare_v3.2 (1946 nós): nenhum nome e nenhuma descrição diferentes do original, e no EMStudio 65 unidades em 114 com o proxy e 2 épocas em 3 com um modelo, como no original. Continuam diferentes os 9 «vem depois de» entre duas US, que o pyArchInit escreve «Copre», e os grupos de lugar do sítio e da área com o estudo, que o pyArchInit acrescenta.
- **Fichas DOC.** Desde a 5.19.3-alpha o ficheiro de um documento nascido no EMStudio vai também para `doc_usv`, como o s3dgraphy quer para uma ficha DOC; os triggers do pyArchInit copiam-no para `d_interpretativa`. Antes ficava vazio na importação e só se preenchia ao regressar de uma sala, e a comparação assinalava 37 fichas de TempluMare como diferentes.
- **Onde está o sítio.** Desde a 5.19.4-alpha o em.json de um sítio nascido no pyArchInit indica o seu sistema de referência (o das suas camadas SIG, se métrico) e uma origem no centro dos seus desenhos, arredondada a 10 m. Sem isso, o EMStudio listava as plantas da sala mas não as desenhava no Space. Um em.json que já o indica (TempluMare, do EMStudio) fica como está.

### 5.0.1 Exportar o projeto EM para o EMStudio, com os seus ficheiros

Desde a **5.13.131-alpha**. O em.json que o pyArchInit escreve em `pyarchinit_EM_folder` leva os caminhos dos ficheiros (`proxies/SU002.glb`, `DosCo/D.05 ….pdf`, `../RB/…`), mas não os ficheiros: aberto a partir daí, o EMStudio não encontra nem os proxies nem os documentos. A entrada de menu **Extended Matrix → Esporta progetto EM per EMStudio…** (Exportar projeto EM para o EMStudio) cria a pasta de um projeto EM completo, com a árvore padrão da biblioteca s3dgraphy — aquela em que o EMStudio procura os ficheiros:

```
<projeto>/
  EM/            o em.json
    DosCo/       os documentos (D.01, D.02.03 …)
    proxies/     os proxies 3D das unidades (<unidade>.glb)
  RB/            o levantamento (LOD0, LOD1 …, texturas, mosaicos)
  SB/            os modelos obtidos a partir das fontes
  RM/            os modelos de representação
```

1. Escolhe o **sítio**.
2. Escolhe a **pasta do projeto**. Se estiver vazia, ou se já for um projeto EM (tem uma pasta `EM/`, ou é a pasta `EM/` de um projeto), o projeto é ela; caso contrário — a Secretária, uma pasta com outros ficheiros —, o pyArchInit cria lá dentro uma pasta nova com o nome do sítio (por exemplo `Temple/`). A pasta escolhida fica memorizada para a vez seguinte.
3. O pyArchInit exporta o sítio como **Esporta sito in em.json…** (Exportar sítio para em.json) — na pasta de trabalho `pyarchinit_EM_folder`, portanto com a narrativa preparada no painel (§10.8) — e copia o em.json para `EM/`. Depois copia ao lado dele, no caminho que o em.json escreve, **cada ficheiro citado que a base de dados conhece**: os media importados com o em.json (§5.0). Um ficheiro citado só pelo nome — o url dos documentos e dos extratores, que o EMStudio vai buscar a `DosCo` — vai para `EM/DosCo/`. Se o original não estiver acessível (o disco externo desligado), o ficheiro é tirado da pasta **Image resize** quando lá está o mesmo ficheiro (modelos 3D e PDF, copiados tal como estão); uma imagem não: lá está reduzida a PNG, já não é o ficheiro citado. Uma barra de progresso conta os ficheiros.
4. O resumo diz quantos ficheiros foram copiados e quantos já lá estavam, **quantos recursos do em.json o EMStudio encontra a partir do projeto** — contados pelo resolvedor da biblioteca, o mesmo que o EMStudio usa —, os ficheiros citados que a base de dados não tem, por pasta, a copiar à mão a partir do projeto original, e os ficheiros copiados cujo **sha256** não é o que está escrito no em.json. **Mostrar Detalhes…** lista-os um a um. Os botões: **Apri in EMStudio** (Abrir no EMStudio: abre o em.json do projeto), **Apri la cartella** (Abrir a pasta), **Chiudi** (Fechar).

Voltar a exportar para a mesma pasta não copia de novo o que já lá está e **não sobrescreve um ficheiro do projeto que seja diferente** do da base de dados (pode ser trabalho feito no EMStudio): o resumo di-lo («lasciati come sono», deixados como estão); para o substituir, apaga-o e volta a exportar. O em.json anterior, se for diferente, fica ao lado como `<sítio>.em.json.bak`.

No TempluMare (a base de dados da importação do §5.0, com o disco externo desligado): 96 ficheiros copiados (238,7 MB: os 65 proxies e 31 documentos, todos com o sha256 escrito no em.json); o EMStudio encontra a partir do projeto 96 dos 536 recursos; ficam por copiar à mão os 343 ficheiros que a base de dados nunca teve — o levantamento de `RB/` (158) e os modelos de `SB/` (175), que não são media, incluindo os `.blend` — mais as 10 fotos JPG de `DosCo`, que se copiam dos originais com o disco ligado.

### 5.0.2 Plantas e alçados a partir dos modelos 3D

Desde a **5.13.134-alpha**. Um em.json do EMStudio não tem as geometrias GIS da escavação, mas tem os **proxies 3D** das unidades (`EM/proxies/<unidade>.glb`) e a **posição** da cena: EPSG e deslocamentos. Se, na aba **Import**, assinalares a caixa **Ricava piante e prospetti dai modelli 3D** (Obter plantas e alçados a partir dos modelos 3D; por baixo de **Cartella dei file**, não assinalada por predefinição), a importação obtém duas coisas a partir dos proxies.

- **A planta de cada unidade**, na camada `pyunitastratigrafiche` (as «UE horizontais»), no sistema do em.json. É a sombra do modelo vista de cima, com os seus buracos, simplificada a 1 cm.
- **Os desenhos verticais**, na camada `pyunitastratigrafiche_usm` (as «UE verticais»). São os **alçados do sítio** a partir de norte, este, sul e oeste, com todas as unidades que se veem desse lado, e o **alçado de cada unidade**. A unidade é vista de frente para o seu lado comprido, do lado virado para o centro da escavação; uma unidade quase quadrada é vista a partir do centro.

Os desenhos verticais estão em coordenadas do desenho: **X = metros ao longo da vista, Y = cota**. Ficam lado a lado, a 10 m de distância. No alçado norte quem observa está a norte, por isso o este fica à esquerda.

1. Assinala a caixa. O botão **Scegli…** (Escolher…) abre a janela **Geometrie dai modelli 3D** (Geometrias dos modelos 3D), com:
    - a posição lida do em.json;
    - o **Spostamento Z** (deslocamento Z), com as cotas que daí resultam, atualizadas à medida que o alteras;
    - as caixas **Nord**, **Est**, **Sud**, **Ovest** (norte, este, sul, oeste) dos alçados do sítio;
    - a tabela das unidades com um proxy, com as colunas **Pianta** (planta), **Prospetto** (alçado) e **Stato** (estado). O estado pode ser: ok, ficheiro não encontrado, formato não suportado, demasiado grande, usa o 3D de outra unidade, já tem uma planta ou um desenho vertical feito à mão.

    **Tutte** e **Nessuna** (todas/nenhuma) assinalam e desmarcam as caixas; **Conferma** (Confirmar) guarda a escolha. Se não abrires a janela, vale a escolha predefinida: todas as unidades com um proxy legível, com planta e alçado, exceto as que já têm um desenho feito à mão; os quatro lados; o deslocamento Z do em.json.
2. **Anteprima** (Pré-visualização) acrescenta a linha «Dal 3D: … piante, … prospetti del sito, … prospetti di unità (si calcolano all'Applica)» (Do 3D: … plantas, … alçados do sítio, … alçados de unidades; calculam-se ao aplicar).
3. **Applica** (Aplicar) escreve as fichas, depois os media e por fim os desenhos, com uma barra de progresso. O resumo acrescenta a linha «Dal 3D: …», com as unidades ignoradas e o motivo, incluindo aquelas cujo modelo não se encontra ou não se consegue ler.

**O sistema de referência da base de dados.** Se houver geometrias para escrever, o pyArchInit compara o sistema das duas camadas com o do em.json antes de escrever seja o que for:

| Camada da base de dados | O que acontece |
|---|---|
| o mesmo EPSG do em.json | importa |
| outro sistema métrico (por exemplo 3004) | pergunta «Converto le piante in EPSG:3004 del database?» (Converto as plantas para o EPSG:3004 da base de dados?), com **Converti** (Converter) ou **Annulla** (Cancelar). Os alçados nunca são convertidos: estão em coordenadas do desenho |
| em graus (4326) ou sem sistema (-1) | interrompe-se: recria a base de dados no sistema do em.json, ou retira a marca da caixa e importa só as fichas. A mensagem diz qual é a camada que não serve: se for só a dos desenhos verticais, podes também desmarcar os alçados e os lados em **Scegli…** e importar só as plantas (e vice-versa) |
| um código EPSG obsoleto (TempluMare: 31700) | o seletor do QGIS esconde-o: cria a base de dados no código atual (31700 → 3844, o mesmo Stereo 70) e o pyArchInit converte. Desde a 5.19.3-alpha a mensagem de paragem propõe o código atual; a conversão não move as coordenadas (0,00 m em TempluMare) |

Se escolheres Annulla, ou se a importação se interromper, a base de dados fica como estava. Sem a caixa, ou sem proxies utilizáveis, não há nenhuma verificação e importam-se só as fichas, como antes.

**Documentos e ligações.** Cada desenho é um documento da ficha **Documentazione** (Documentação), do tipo **Planimetria** (planta) ou **Prospetto** (alçado) — os termos do tesauro na língua do plugin —, com um nome de código:
- `3D-PLA` para a planta;
- `3D-PRO-N`, `3D-PRO-E`, `3D-PRO-S`, `3D-PRO-W` para os lados do sítio;
- `3D-PRO-<tipo><US>` para uma unidade, por exemplo `3D-PRO-US002`.

O mesmo tipo e o mesmo nome estão nos polígonos (`tipo_doc`, `nome_doc`) e na lista **Documentazione** da ficha UE. Assim, a partir da ficha Documentazione o documento carrega as suas «UE horizontais» ou «UE verticais», e a partir da ficha UE a linha do documento faz o mesmo. Cada polígono tem como desenhador «pyArchInit 3D», o ficheiro do proxy em **rilievo originale** (levantamento original) e o centroide em **coord**.

**Reimportar.** Uma nova importação com a caixa assinalada substitui só os desenhos derivados do sítio, ou seja, os que têm como desenhador «pyArchInit 3D» e um nome que começa por `3D-`; os desenhados à mão não são tocados. Se corrigiste um polígono derivado e queres mantê-lo, muda-lhe o desenhador. Para acrescentar os desenhos a um sítio já importado basta reimportar o mesmo em.json com a caixa assinalada: as fichas não mudam. O em.json não muda: os desenhos derivados e as respetivas linhas da lista Documentazione ficam no pyArchInit e não são exportados.

**A vista USM.** As bases de dados SQLite criadas a partir do modelo tinham uma vista `pyarchinit_usm_view` que mostrava apenas as unidades do tipo USM. A primeira importação que escreve desenhos verticais devolve-lhe a definição do pyArchInit, a mesma do PostgreSQL, que mostra os desenhos verticais de todas as unidades, e o resumo di-lo. O mapa da narrativa (§10.10) vai buscar as plantas de todas as unidades à camada das plantas, e nunca usa os alçados derivados.

No TempluMare, numa base de dados nova em EPSG:31700 com 851 fichas, a importação produziu em cerca de um minuto:
- 65 plantas: o templo, 42 × 49 m, em torno de X 327 285, Y 448 355;
- 4 alçados do sítio e 64 alçados de unidades (USV105, que é plana, não tem alçado);
- 69 documentos.

O em.json diz para somar **500 m** às cotas do 3D, e assim as cotas ficam entre 991 e 1004 m, enquanto o templo está à volta dos 495 m. O deslocamento Z do em.json deve, portanto, ser verificado; na janela podes pô-lo a 0.

### 5.0.3 Secções ao longo das linhas, a partir dos modelos 3D

Desde a **5.13.135-alpha**. Depois da importação (§5.0, com os media ou com a **Cartella dei file**), as linhas de secção que traças na camada das secções (`pyarchinit_sezioni`) do sítio cortam os proxies 3D das unidades. Cada linha torna-se uma **secção** na camada dos desenhos verticais `pyunitastratigrafiche_usm`, com o perfil cortado de cada unidade que a linha atravessa.

1. Traça uma ou mais linhas na camada `pyarchinit_sezioni`, com o **sito** (sítio) e um **id_sezione** (por exemplo «A»). Uma linha pode ter vários troços.
2. Escolhe **Extended Matrix → Sezioni dai modelli 3D…** (Secções a partir dos modelos 3D) e o sítio. A janela **Sezioni dai modelli 3D** mostra:
    - a posição do em.json memorizado na importação;
    - o **Spostamento Z** (deslocamento Z), com as cotas que daí resultam;
    - quantas unidades têm um modelo 3D;
    - a tabela das linhas do sítio: **Taglia** (cortar), **Sezione** (secção), **Descrizione** (descrição), **Area** (área), **Tratti** (troços), **Lunghezza (m)** (comprimento) e o **Documento** em que se tornará.
3. **Taglia** calcula e escreve, com uma barra de progresso; o resumo diz quantas unidades cortou cada secção, as unidades ignoradas e o motivo, e as linhas que já tinham outro documento.

**Como se lê uma secção.** Em coordenadas do desenho: **X = metros ao longo da linha a partir do seu primeiro ponto, Y = cota**. O primeiro ponto (A) fica à esquerda, por isso numa linha traçada de oeste para este quem observa está a sul; a nota do documento diz em que X fica o ponto A. A coluna **Lunghezza (m)** está sempre em metros, mesmo que a camada das secções esteja em graus. O perfil de uma unidade é tudo o que fica dentro do seu contorno cortado. As secções ficam à esquerda dos alçados (X negativo), a 10 m umas das outras.

**Documentos e ligações.** Cada secção é um documento **Sezione** (secção; o termo do tesauro na língua do plugin) com o nome `3D-SEZ-<id_sezione>`, por exemplo `3D-SEZ-A`. O mesmo tipo e o mesmo nome estão:
- nos polígonos;
- na lista **Documentazione** (Documentação) da ficha UE;
- e, se a linha ainda não tinha um, também na linha de secção. Assim, a ficha Documentazione carrega em conjunto a linha e as «UE verticais» da secção. Uma linha que já tem outro documento não é tocada: o resumo di-lo.

**Refazer uma secção.** Voltar a executar o comando sobre a mesma linha substitui só essa secção e deixa-a no mesmo lugar na camada; se entretanto tiver crescido ao ponto de tocar noutra secção, passa para a esquerda de todas. Uma linha deslocada que já não encontra nenhuma unidade perde a secção anterior. Se o nome mudar (um **id_sezione** corrigido, ou uma segunda linha com o mesmo id, que faz os nomes passarem a `3D-SEZ-A-<gid>`), a secção com o nome antigo desaparece e a linha fica com o novo. Reimportar o em.json com plantas e alçados (§5.0.2) não mexe nas secções.

**Sistemas de referência.** As linhas são levadas para o sistema do em.json, se a camada das secções tiver outro. Se a camada não tiver sistema (`-1`, como no modelo SQLite), as coordenadas são usadas tal como estão e o resumo di-lo. O comando interrompe-se se o sítio não tiver um em.json importado, se o em.json não disser onde está a cena, se não tiver sido escolhida nenhuma linha, se nenhuma unidade tiver um modelo 3D que se encontre (importa o em.json com os media, ou liga o disco dos proxies) ou se a camada dos desenhos verticais não for métrica. Uma unidade que a linha atravessa mas cujo modelo não é fechado é ignorada, e o resumo diz «la sezione non si chiude (modello aperto)» (a secção não fecha: modelo aberto).

No TempluMare, uma linha de oeste para este através da cella corta 21 unidades em cerca de 3 segundos: muros, fundações, degraus, o altar e o telhado.

A via yEd/GraphML, para mover unidades entre grupos, é a que se segue.

Para modificar a base SQL movendo UE entre grupos em GraphML:

1. Abre o GraphML no **yEd**
2. Arrasta uma UE para outro grupo, guarda
3. Volta ao diálogo → aba **"Import"**
4. **Marca** a checkbox *"Update SQL on import (struttura/area/...)"*
5. Carrega o GraphML modificado

O sistema executa uma transação atómica: se algo falhar, **rollback completo** (o DB fica inalterado). Os grupos `adhoc` nunca escrevem SQL — apenas atualizam `groups_<sítio>.graphml`.

A partir de 5.6.0-alpha o walker de import é **recursivo** e suporta folders aninhados (p. ex. cadeia toponímica `nazione > regione > provincia > comune > UE`). Quando ciclos são detetados no grafo de folders, é levantada a exceção `CycleDetectedError` e o import é abortado com rollback.

---

## 6. CLI (alternativa ao diálogo)

Para scripts / batch:

```bash
# Exportar
python scripts/s3dgraphy_sync.py export \
    --db <path> --sito <name> --mapping pyarchinit_us_mapping \
    --output <out.graphml> --group-by struttura

# Listar grupos ad-hoc
python scripts/s3dgraphy_sync.py paradata list-groups \
    --db <path> --sito <name>

# Adicionar autor
python scripts/s3dgraphy_sync.py paradata add-author \
    --db <path> --sito <name> --name "Marco Pacifico" \
    --orcid "0000-0002-1234-5678" --role curator
```

Exit codes: 0 = sucesso, 1 = erro de bridge, 2 = erro argparse.

---

## 7. Resolução de problemas

| Sintoma | Causa | Solução |
|---|---|---|
| "no such column: node_uuid" | Migração Phase 1 não executada | Reiniciar QGIS, reabrir o DB |
| GraphML vazio | DB sem rapporti / filtro de area demasiado restrito | Verificar us_table.rapporti |
| "rapporti devem ser TEXT" | Inseriste um número como integer | Os campos UE/Area são **TEXT**, não integer |
| Capitalização errada em rapporti | "copre" minúsculo no DB | Usa "Copre", "Coperto da" capitalizados |
| `DeprecationWarning` em ficheiro 5.5.x | Ficheiro legacy `ActivityNodeGroup + group_kind` | O projector promove-o em memória para `LocationNodeGroup`. Reexporta para migrar o ficheiro em disco. |
| As linhas da swimlane mostram um texto longuíssimo | As versões anteriores usavam a Descrizione da periodização como etiqueta | Atualiza o plugin e reexporta, e/ou preenche **Datazione estesa** com um nome curto |
| As épocas da swimlane estão na ordem errada (ex. Bronze acima do Tardo-antigo) | As linhas são ordenadas por **Cronologia Inicial**; datas a.C. inseridas como números positivos (1650 em vez de -1650) são ordenadas como d.C. | Na Ficha de Periodização insere os anos a.C. como números negativos e reexporta. O resumo da exportação mostra agora um aviso "⚠️ Periodizzazione: ..." com a lista dos períodos a corrigir |
| O EMStudio abre o em.json exportado mas não encontra nem os proxies 3D nem os documentos | O em.json de `pyarchinit_EM_folder` leva os caminhos dos ficheiros, não os ficheiros | Exporta com **Extended Matrix → Esporta progetto EM per EMStudio…** (§5.0.1) e abre o em.json do projeto |

---

## 8. Documentação técnica

Para aprofundar arquitetura, decisões de design e roadmap:

- Specs: `docs/superpowers/specs/2026-05-*-design.md`
- Plans: `docs/superpowers/plans/2026-05-*.md`
- Dev log: `docs/superpowers/dev-log/T5.4_PyArchInit_Dev_Log.md`

Carry-over diferidos:
- **AI08-F3**: heurísticas de auto-layout (bin-packing de sub-grupos) — ainda diferido
- **AI09**: TimeBranchNodeGroup mapping — futuro
- **Phase 3**: SyncEngine + REST API — futuro
- **Phase 4**: GraphDBBackend + SPARQL — futuro

Entregues:
- **AI07** (5.6.0-alpha, 2026-05-10): migração `LocationNodeGroup` com enum `kind` + cadeia toponímica + pertenças multidimensionais
- **AI08-F1** (fundido em AI07): nesting hierárquico nativo via `is_primary`

---

## 5. yEd-aware Import — importar graphmls editados externamente (5.8.x)

A partir de **5.8.0-alpha** a bridge é **bidirecional também para graphmls criados diretamente em yEd** (isto é, sem passar antes por uma exportação pyarchinit). O pyarchinit reconhece automaticamente os graphmls «yEd-raw» — aqueles que não trazem data keys `pyarchinit.*` — e importa-os através de um dispatch dedicado que mapeia o prefixo do label do nó → tipo estratigráfico, reconhece linhas de TableNode como períodos, percorre os group folder como dimensões arqueológicas e deixa o utilizador escolher uma política para as edges que tocam folders.

### 5.1 Lançamento em 6 marcos

| Marco | Tag | O que adiciona |
|---|---|---|
| **yE-A** | `yed-import-foundation-5.7.5-alpha` | `yed_detector.py` — flag de flavor `yed-raw` / `pyarchinit-projected` |
| **yE-B** | `yed-import-classifier-5.7.6-alpha` | `yed_classifier.py` — enum `ClassificationKind` com 13 valores (US/USV/SF/VSF/RSF/DOC/COMB/PROP/...) + regex order-sensitive |
| **yE-C** | `yed-import-parsers-5.7.7-alpha` | `yed_table_parser.py` (PeriodCandidate a partir das linhas de TableNode) + `yed_group_walker.py` (FolderCandidate com auto-dimension a partir do prefixo do label: VA01→attivita / AR01→area / etc.) |
| **yE-D** | `yed-import-pipeline-5.8.0-alpha` | `yed_import_pipeline.py` — orquestrador `import_yed_raw()` + 5 write functions + `FolderEdgePolicy` (SKIP/FAN_OUT/REPRESENTATIVE/SYNTHETIC) + paradata via `ParadataStore` + sentinela `_DryRunRollback` + DbHandle PG+SQLite |
| **yE-E** | `yed-import-dialog-5.8.2-alpha` | `gui/yed_import_dialog.py` — `YedImportDialog(QWizard)` com 5 páginas (classifier / periods / folders / policy / preview) + dataclass `YedOverrides` + persistência sidecar `<graphml>.yed_overrides.json` |
| **yE-Closure** | `yed-import-closure-5.8.3-alpha` | Esta documentação + dev-log + CHANGELOG. |

### 5.2 Como funciona — fluxo do utilizador

1. **Abra um graphml no QGIS através do menu Import GraphML** (mesmo path do fluxo pyarchinit-projected existente).
2. O pyarchinit deteta automaticamente que é yEd-raw (sem keys `pyarchinit.*`) → faz dispatch para o novo branch em vez de cair no path legacy.
3. Abre-se o assistente `YedImportDialog` com **5 páginas**:
   - **1/5 Classifier** — tabela com uma linha por leaf node. Cada linha mostra `label` + `auto_kind` (por ex. `us_real` / `usv_virtual` / `property`) + uma combobox de override `user_kind`. O botão **Aceitar auto** repõe cada linha no seu `auto_kind` (limpa todos os overrides).
   - **2/5 Periods** — uma linha por TableNode-row parseada, colunas editáveis `periodo` + `fase`. As datas (`datazione_iniziale`/`finale`) ficam vazias: os graphmls yEd-raw não trazem datas.
   - **3/5 Folders** — uma linha por group folder. Combobox de `dimension` (attivita / area / struttura / settore / ambient / saggio / quad_par / `skip` para excluir). `value` editável (default = `auto_value` derivado do prefixo do label).
   - **4/5 Rapporti policy** — 4 radio buttons para tratar as edges que tocam folders:
     - **SKIP** (default): descarta as edges folder-touching. As edges leaf-to-leaf passam intactas.
     - **FAN_OUT**: uma edge `folder_A → folder_B` expande-se para `N×M` pares de leaves (produto cartesiano dos membros).
     - **REPRESENTATIVE**: usa o primeiro membro de cada folder como proxy.
     - **SYNTHETIC**: cria uma linha us_table por folder (`unita_tipo='VA'` virtual activity) + reconecta as edges através destas âncoras.
   - **5/5 Preview** — dry-run de `import_yed_raw(overrides=..., dry_run=True)`. Mostra counts (us / inv / period / paradata) **sem commit**. Clicar **Finish** confirma, **Cancel** abandona.
4. Em **Finish** o assistente guarda os seus overrides num **sidecar JSON** `<graphml>.yed_overrides.json` ao lado do ficheiro. Reabrir o mesmo graphml pré-carrega o sidecar, pelo que os seus overrides anteriores voltam pré-aplicados.

### 5.3 Encaminhamento de destinos

O dispatch usa `_classify_destination` (em `yed_import_pipeline.py`) para classificar cada leaf:

| ClassificationKind | Destino | Nota |
|---|---|---|
| US_REAL | `us_table` (`unita_tipo='US'`) | a partir do label `^US\d+` |
| US_MASONRY | `us_table` (`unita_tipo='USM'`) | a partir de `^USM|USR|USS` |
| US_DOCUMENTARY | `us_table` (`unita_tipo='USD'`) | a partir de `^USD\d+` |
| USV_VIRTUAL | `us_table` (`unita_tipo='USV'`) | a partir de `^USV\d+` |
| USV_FORMAL | `us_table` (`unita_tipo` derivado do prefixo do label: USVs/USVn/USVc) | a partir de `^USVs|USVn\d*$` |
| **REUSED_SPECIAL_FIND** (RSF — **5.8.1**) | `us_table` (`unita_tipo='RSF'`) | a partir de `^RSF\d+` (s3dgraphy 0.1.42, spolia) |
| SPECIAL_FIND | `inventario_materiali_table` | a partir de `^SF\d+` |
| VIRTUAL_FIND | `paradata` (via `ParadataStore`) | a partir de `^VSF\d+` |
| DOCUMENT | `paradata` | a partir de `^D\.\d+` |
| COMBINER | `paradata` | a partir de `^C\.\d+` |
| PROPERTY | `paradata` | keyword no label (`material`/`position`/`width`/...) |

**Decisão do utilizador 2026-05-13**: as USV* (virtuais) são «unità tipo» (continuam unidades estratigráficas) e vão para `us_table`, não para paradata. Apenas DOC/COMB/PROP/VIRTUAL_FIND permanecem em paradata.

### 5.4 Sidecar JSON — esquema

Versionado para forward-compat:

```json
{
  "version": 1,
  "saved_at": "2026-05-13T17:57:00+00:00",
  "graphml_path": "/absolute/path/to/file.graphml",
  "classifier": {
    "n0::n0::n0": "us_real",
    "n0::n0::n2": "us_real"
  },
  "periods": {
    "p0": {"periodo": 5, "fase": 7}
  },
  "folders": {
    "f0": {"dimension": "struttura", "value": "S01"}
  },
  "policy": "fan_out"
}
```

Só os campos MODIFICADOS pelo utilizador são persistidos (diff). Valores `ClassificationKind` desconhecidos (por ex. de futuras releases de s3dgraphy) são silenciosamente ignorados ao carregar.

### 5.5 CLI para ingest scripted

Para CI / re-runs em batch:

```bash
python scripts/import_yed_graphml.py /path/to/file.graphml \
    --site Al-Khutm \
    --db /path/to/khutm2.sqlite \
    --policy skip \
    --overrides /path/to/file.graphml.yed_overrides.json \
    --dry-run
```

Mutex `--db` / `--conn-str` para backend SQLite vs PostgreSQL. `--overrides` é opcional (sem overrides = defaults yE-D). `--auto-defaults` é uma flag no-op forward-compat.

### 5.6 Limitações conhecidas

- **Sem edição de datas no assistente**: os graphmls yEd-raw não trazem `datazione_iniziale`/`datazione_finale`. A página Periods só edita `periodo` + `fase` (targets FK).
- **API ParadataStore parcial**: o upstream s3dgraphy ainda não fornece `add_virtual_us` / `add_document` / `add_combiner` / `add_property`. O yE-D regista «skip — method missing» por cada leaf paradata mas contabiliza as tentativas no preview.
- **PropertyNode → Path B (sem ligação a US)**: os nós PROPERTY são escritos sem US alvo. O assistente emite um warning. Futuro: follow-up yE-Closure para adicionar «assign target» na UI.
- **Multi-DB**: o sidecar JSON é por graphml, não por DB. Importar o mesmo graphml em DBs diferentes reutiliza os mesmos overrides para todas.

### 5.7 Cobertura de testes final

| Suite | Test | Cobertura |
|---|---|---|
| yE-A | `test_yed_detector.py` | deteção de flavor |
| yE-B | `test_yed_classifier.py` | 13 ClassificationKind + regex order-sensitive |
| yE-C | `test_yed_table_parser.py` + `test_yed_group_walker.py` | parse PeriodCandidate + FolderCandidate |
| yE-D | `test_yed_rapporti_policy.py` (7) + `test_yed_import_pipeline.py` (15) + `test_yed_pipeline_integration.py` (9 incl. 2 L1 overrides e2e) | políticas + write functions + dispatch |
| yE-E | `test_yed_import_dialog.py` (5 sidecar JSON) + `test_import_yed_graphml_cli.py` (3) | persistência sidecar + CLI |

**Suite total pós-rollout**: 354 passed / 42 skipped (PG-L1 requerem psycopg2).

### 5.8 Atualização 5.8.5-alpha (yed-fastfix)

Pack de correções de comportamento sobre `5.8.3-alpha` que melhora a qualidade do re-export GraphML após um import yEd-aware. Alterações relevantes para o utilizador final:

- **Paradata multi-folder**: as labels DOC / Combinar / Extractor / property partilhadas entre vários folders yEd (p. ex. `material` referenciado a partir de VA01 + VA04 + VA05) geram agora UMA linha em `us_table` POR ocorrência — visibilidade multi-folder restaurada no GraphML re-exportado. Compromisso: o dedup por identidade (colapso de `D.01` / `D.01-2` / `D.01bis` numa única linha) já não se aplica à segunda/terceira ocorrência.
- **Rapporti recíprocos**: cada edge yEd `a → b` escreve o rapporto direto na linha de `a` E o inverso na linha de `b` (`<<` / «Coperto da» / etc.). Os DOC mostram agora todas as ligações extractor de entrada no formulário Scheda US.
- **Strip do prefixo `us` numérico**: `US100` → `us='100'` `unita_tipo='US'` (antes `us='US100'`). SF/VSF/RSF são escritos em modo dual em `us_table` + `inventario_materiali`.
- **Auto-fill periodo/fase**: a pertença de uma linha TableNode yEd a um período propaga-se para `us_table.periodo_iniziale`/`fase_iniziale` + `periodizzazione.cont_per`.
- **Classifier BPMN-aware**: `D.NN` (BPMN data-object) → `DocumentNode`, `D.NN.MM` (plain) → `ExtractorNode` — preserva a distinção semântica EM 1.5.
- **Re-import idempotente**: voltar a executar o mesmo import salta as linhas já presentes; sem rollback por colisão UNIQUE na passagem repetida.
- **Paleta USV**: os nós USV renderizam-se agora com o paralelogramo azul canónico EM (antes retângulo com borda vermelha).

### 5.9 yE-F paradata multi-pasta (5.9.0-alpha)

Evolução estrutural de `yed-fastfix-5.8.5-alpha`: o compromisso do Bug R B1 (uma linha `us_table` por ocorrência, com `us='D.01_2'` / `us='D.01_3'`) foi superado. Uma folha paradata (DOC / Combinar / Extractor / property) partilhada entre várias pastas yEd produz agora **uma única linha** em `us_table` por label canónico, e a multi-pertença é preservada numa nova coluna `other_locations`.

Alterações visíveis para o utilizador final:

1. **Novo widget "Outras atividades" na ficha US/USM**: no separador *Periodizzazione* aparece um `QListWidget` etiquetado "Outras atividades" — visível **apenas** quando `unita_tipo` é uma tipologia paradata (`DOC`, `Combinar`, `Extractor`, `property`). O utilizador pode selecionar vários códigos de atividade; a seleção é serializada como lista JSON na nova coluna `other_locations`.
2. **Novo item de menu QGIS**: `Plugins → pyArchInit → Migrazioni → Aggiungi colonna other_locations (yE-F)`. Tem de ser executado **uma vez** em cada DB preexistente para adicionar a nova coluna (as DB criadas pós-5.9 já têm a coluna).
3. **Import yEd-aware melhorado**: uma folha paradata que aparece em N pastas yEd gera agora **apenas 1** linha `us_table` (já não N linhas com sufixo `_2`/`_3` como em 5.8.5). A primeira pasta encontrada torna-se a `attivita` principal; as pastas secundárias são listadas em `other_locations`. No **export** são emitidas N cópias visuais yEd (uma por pasta), todas partilhando o mesmo `node_uuid` canónico para garantir a identidade round-trip.

**Retrocompatibilidade**: os dados produzidos pelo Bug R B1 em 5.8.5-alpha (linhas com sufixo `_2`/`_3`) permanecem legíveis sem qualquer conversão automática. A lógica nova aplica-se aos novos imports; as linhas legacy continuam a comportar-se como antes.

Predecessor: ver secção 5.8 (`yed-fastfix-5.8.5-alpha`) para o comportamento substituído.

---

## 6. Gerar continuidade (fichas CON)

No painel **«Verifica rapporti»** — disponível como separador dentro do diálogo de importação/exportação do s3dgraphy — encontra-se o botão **«Genera continuità»** (rótulo mantido em italiano como no plugin). Para o sítio atualmente selecionado, esta funcionalidade cria automaticamente as **fichas de continuidade** das US/USM cuja vida se estende por mais de um período.

Se a janela foi aberta sem uma base de dados, o painel di-lo em cima e mantém os botões desativados, sem abrir nenhum aviso: abre uma base de dados do pyArchInit e volta a abrir a janela. O painel lê os sítios quando abres o seu separador; se a base de dados não responder (um servidor PostgreSQL desligado), indica o motivo e não volta a tentar sozinho: quando o servidor voltar a estar ligado, clica em **Riprova** (tentar novamente).

### 6.1 O que faz

1. Percorre todas as US/USM do sítio em que **período inicial ≠ período final** (ou seja, cuja vida se estende por mais do que um período).
2. Para cada uma cria ou atualiza uma ficha de continuidade chamada **`CON_<us>`** (p. ex. `US5` → `CON_US5`).
3. A ficha CON **herda** da unidade-mãe: sítio, área (mais as áreas secundárias), estrutura e todo o intervalo de períodos (inicial → final). A sua descrição é gerada automaticamente.
4. Escreve uma **relação de continuidade recíproca** em ambos os lados: na CON e na sua unidade-mãe.

> **A fase, por si só, não conta.** A regra olha o **período**: uma USM que vai de **2/3 a 2/4** — mesmo período, muda só a fase — não gera nada. Se as tuas unidades sobrevivem de fase em fase dentro do mesmo período, marca **«anche i salti di fase»** («também os saltos de fase») ao lado do botão: então esses saltos também contam, desde que **ambas** as fases estejam preenchidas. Uma unidade que não se move — mesmo período e mesma fase — nunca é uma continuidade. A caixa começa **sem marca**, e vale para a pré-visualização e para a escrita ao mesmo tempo.

### 6.2 Idempotência

A operação é **idempotente**: voltar a executá-la não duplica as fichas existentes — atualiza as `CON_<us>` existentes se os dados da unidade-mãe tiverem mudado.

### 6.3 Pré-visualização (dry-run) e cópia de segurança

Antes de escrever é mostrada uma **pré-visualização dry-run** com as contagens: quantas fichas há a **criar**, a **atualizar**, **inalteradas** e quantas **órfãs**. As alterações são aplicadas **apenas após confirmação** (botão «Genera»). Ao aplicar é feita primeiro uma **cópia de segurança da base de dados** automática.

Uma ficha CON é **órfã** quando a sua unidade-mãe já não se estende por vários períodos (p. ex. o seu período inicial e final foram tornados iguais). Por predefinição as órfãs são apenas **assinaladas**; uma **caixa de seleção** («Rimuovi anche le CON orfane») permite optar por removê-las.

**Uma continuidade escrita à mão é reconhecida.** Uma ficha CON cujas relações nomeiam uma única unidade — `> 12`, ou «Continuidade posterior a 12» — é a continuidade dessa unidade, chame-se como se chamar: o gerador **atualiza-a** (arco de períodos, rótulo canónico) e o nome continua a ser o seu. Não nasce uma segunda: a continuidade é **uma por unidade**. Se também existir uma `CON_<us>` canónica, ganha essa e a outra fica órfã, a decidir à mão.

### 6.4 Na exportação Extended Matrix

As fichas `CON_<us>` geradas desta forma aparecem no **em.json** do Extended Matrix como **elementos de continuidade** (a exportação GraphML está retirada, §2.3).

---

## 7. Verificação de paradoxos temporais (estratigráficos)

No painel **"Verifica rapporti"** (Verificar relações — uma aba do diálogo de import/export do s3dgraphy), a verificação agora também assinala os **paradoxos temporais**: quando o período/fase atribuído a uma unidade contradiz a estratigrafia observada. A estratigrafia é o dado de referência, por isso as correções automáticas deslocam os **períodos**, não as relações.

### 7.1 O que deteta
- **Inversão temporal**: duas unidades datadas ligadas por uma relação de ordem (p. ex. US5 «cobre» US7) em que a unidade mais recente na estratigrafia se revela inteiramente mais **antiga** por período.
- **Contemporaneidade incoerente**: unidades declaradas contemporâneas (igualdade física / vínculo) mas com intervalos cronológicos **disjuntos**.
- **Não avaliável**: relação de ordem em que pelo menos uma das duas unidades não tem um período datável (apenas assinalado, sem correção).

Nota sobre o limite: dois períodos **adjacentes que se tocam** num único ponto cronológico são considerados sobrepostos → **não** constituem um paradoxo (benefício da dúvida).

### 7.2 Correção automática e sugestões
- Quando um único deslocamento resolve o conflito, a verificação propõe deslocar a unidade **mono-período** em conflito com a maioria dos seus vizinhos, escolhendo o período de deslocamento mínimo; para as contemporaneidades com uma unidade não datável copia o período do vizinho datado.
- Nos casos ambíguos — empate, unidades **multi-período** (p. ex. fichas CON), nenhum período válido — não corrige automaticamente: fornece uma **sugestão «o quê + como»** (p. ex. «Desloca US5 para um período ≥ 3, ou US7 para um período ≤ 1, ou verifica a relação»).

### 7.3 Pré-visualização e backup
- A **pré-visualização** mostra as alterações de período propostas antes de as aplicar.
- Antes de escrever os períodos é efetuado um **backup automático da base de dados** (SQLite e PostgreSQL).
- Após a aplicação, relança a verificação para controlar eventuais paradoxos residuais.

---

## 8. Verificação da cronologia (periodização e fichas)

No mesmo painel **"Verifica rapporti"** (Verificar relações — uma aba do diálogo de import/export do s3dgraphy), desde a versão 5.13.64-alpha a verificação encontra e corrige também problemas de **cronologia** do sítio selecionado. A verificação de paradoxos temporais (secção 7) compara o período de uma unidade com a estratigrafia; esta compara a periodização consigo própria e com as fichas US que a copiam.

### 8.1 O que deteta

O painel agrupa os problemas por tipo. Ao lado dos grupos das relações aparecem quatro grupos novos:

| Grupo | O que assinala | Como é tratado |
|-------|----------------|----------------|
| **Fases com intervalos sobrepostos** | Duas linhas da periodização cujos intervalos de anos se cruzam | Manual: o painel propõe reduzir os intervalos apenas se, depois da redução, restar um intervalo utilizável |
| **Datação da ficha desalinhada** | O campo `datazione` da ficha US diz algo diferente da `datazione_estesa` do seu período/fase | Automático: a periodização é a fonte e a ficha é a cópia, por isso a cópia é reescrita a partir da fonte. Um campo vazio é preenchido da mesma maneira. Uma US sem período é ignorada, porque não há nada para copiar |
| **Periodização com início depois do fim** | `cron_iniziale` maior que `cron_finale` | Manual: são provavelmente datas a.C. sem o sinal menos — o painel propõe reescrever os dois anos como negativos (`-1650` em vez de `1650`); se for um erro de digitação, troque os dois valores à mão |
| **Fase sem anos** | Uma fase cujos anos faltam ou não são legíveis | Só assinalada: não há nada de onde os herdar |

Um exemplo para as sobreposições. A base de dados de exemplo tem duas, e nenhuma traz proposta: as duas fases têm intervalos **idênticos**, e qualquer redução faria uma fase terminar antes de começar. O painel limita-se a dizê-lo; a decisão (juntar as fases, corrigir os anos, deixar como está) cabe ao arqueólogo.

### 8.2 Correção automática e sugestões

**Correções automáticas e propostas.** As correções automáticas estão **já assinaladas**; as propostas **não**, e só são aplicadas se se assinalar a caixa. Antes a regra era diferente: um problema cuja correção exigia uma decisão humana só podia ser lido. Agora tem uma caixa, deixada em branco. Isto vale também para as duas categorias de relações mais antigas que oferecem uma sugestão, isto é, a contradição direta e o ciclo estratigráfico.

Para usar o painel:

1. Selecione no painel o **sítio** a verificar. A verificação é **por sítio**: olha apenas para o sítio escolhido e corrige apenas esse. Numa base de dados com dez sítios isto conta, porque os mesmos números de US existem em todos.
2. Leia a **linha de resumo** acima da árvore: indica quantos problemas há, quantos são corrigíveis automaticamente e **quantas são as propostas a assinalar à mão**.
3. Abra os grupos e selecione um problema para ler o detalhe no painel de pré-visualização.
4. Verifique as caixas. As correções automáticas já estão assinaladas: retire a marca das que não quiser aplicar. Assinale as propostas com que concorda.
5. Aplique as correções. Antes de escrever o que quer que seja é criada uma **cópia de segurança automática** (cópia do ficheiro SQLite ou `pg_dump` para PostgreSQL em `~/pyarchinit_5/pyarchinit_DB_folder/_pga_backups`); a cópia, que já existia para as correções dos campos de período, cobre agora também as cronológicas.
6. Se o resultado não convencer, prima **Annulla ultimo fix** (anular a última correção): a anulação reverte também as correções escritas na tabela da periodização.

### 8.3 Pré-visualização e backup

**A pré-visualização mostra a data calculada.** Para cada unidade citada por um problema, o painel de pré-visualização mostra a sua data calculada numa linha como esta:

`US 4 · 1500–1549 · epoca · has_first_epoch → epoch_2_2`

A linha indica, por ordem, o intervalo de anos, a regra que o produziu e a relação ao longo da qual a restrição viajou, com o nó de onde veio. Quando os dois extremos do intervalo chegam por caminhos diferentes, cada extremo leva a sua etiqueta (`inizio …` e `fine …`), de modo que uma data nunca é atribuída à relação errada. Hoje, numa base de dados normal, cada unidade toma as suas datas do seu próprio período, por isso a maioria das linhas dirá `epoca`. O objetivo da linha não é surpreender, é permitir ver **de onde vem** uma data.

### 8.4 O que se corrige sozinho e o que não

O painel **Verifica rapporti** (verificar relações) reúne as verificações das secções 6–8. As correções com uma única resposta certa chegam já assinaladas; as outras ficam para quem conhece a escavação.

| Problema | Correção |
|---|---|
| unidade relacionada consigo mesma («UE 1 cobre UE 1») | **automática**: a entrada é removida |
| recíproco em falta (A cobre B, mas B não diz «coberto por A») | **automática**: escreve-se em B |
| datação da ficha diferente da do seu período | **automática**: é reescrita |
| contradição direta (A cobre B e B cobre A) | **manual**: escolha qual relação está errada |
| ciclo estratigráfico (A → B → C → A) | **manual**: quebre o ciclo |
| paradoxo temporal (inversão de período, contemporaneidade sem sobreposição) | **manual**: mude o período ou verifique a relação |
| fases sobrepostas, periodização que começa depois de terminar | **manual**, com uma proposta (por exemplo o sinal menos dos anos a.C.) a assinalar |
| tipo de relação inválido, fase sem anos | **apenas aviso** |

**Aplicar correções selecionadas** escreve as correções assinaladas depois de uma cópia de segurança, e **Anular última correção** retira-as. Desde a 5.19.3-alpha uma unidade relacionada consigo mesma é um autolaço mesmo quando o grafo não guarda a aresta: antes era tomada por um recíproco em falta, e a correção automática escrevia uma segunda relação da ficha consigo mesma. A correção remove apenas a entrada que nomeia essa linha, não a UE com o mesmo número de outra área. Também desde a 5.19.3-alpha o painel fala todas as línguas do pyArchInit (11 desde a 5.25.0), botões e explicações dos problemas incluídos.

---

## 9. Como ler os arcos da matrix

Algumas escolhas do desenho da matrix podem parecer estranhas, mas não são erros:

- **Uma seta nunca passa por baixo de um nó.** Quando a coluna de chegada está ocupada, a seta entra na caixa **pelo lado**: é normal.
- **A igualdade não é uma sobreposição.** Uma relação «Uguale a» (Igual a) ou «Si lega a» (Liga-se a) coloca as duas unidades na **mesma linha**, lado a lado, ligadas por **duas linhas horizontais** (o sinal de igual) **sem ponta de seta**.
- **Os arcos redundantes não são desenhados.** Se a UE 1 cobre a 2 e a 2 cobre a 3, a seta de 1 para 3 não aparece, porque não acrescenta nada. Dentro de um **ciclo**, pelo contrário, todos os arcos ficam, porque um ciclo é um erro que é preciso ver.
- **As linhas dizem que relacao sao.** Cinzenta e continua: a sequencia (cobre, enche, apoia-se). **Pontilhada verde**: um corte (`Taglia` / `Tagliato da`), seja qual for a definicao estratigrafica e em qualquer lingua. **Grossa e preta**: a continuidade — um losango pequeno e preto sem nome (o nome aparece ao passar o rato), na coluna da sua unidade, por isso a linha e reta. **Vermelha**: uma seta que sobe pelas faixas, isto e, uma contradicao entre estratigrafia e cronologia; um corte que sobe e vermelho **e** continua pontilhado.
- **Os paradados nunca sao uma linha continua.** Tomam cor e traco das regras do Extended Matrix (`em_visual_rules.json`): castanho-vermelho pontilhado «extraido de», laranja tracejado «proveniencia do dado», ouro tracejado «propriedade», cinzento tracejado «ligacao generica», vermelho-tomate tracejado «combina» (no ficheiro seria continuo: e a unica excecao, porque um arco para um documento nao deve parecer uma sobreposicao).
- **Os paradados ficam por baixo da sua unidade.** As propriedades, os extratores, os combinadores e os documentos de uma unidade estao no seu **grupo**, a moldura tracejada por baixo da sua caixa, como os grupos de paradados do EMStudio: uma linha para cada passo da cadeia (as propriedades, depois extratores e combinadores, depois os documentos), e nao contam nos niveis estratigraficos. Um documento usado por varias unidades aparece no grupo de cada uma, como no EMStudio, e as linhas dos paradados ficam dentro do grupo. Os paradados que nenhuma unidade alcanca tem uma faixa propria no fim («Paradati senza unità»). O cabecalho do painel conta-os a parte: «114 unità · 739 paradati · 3 epoche · 90 rapporti» para o TempluMare (desde a 5.13.126-alpha; antes os paradados entravam nos niveis como unidades, e a matriz de um sitio como o TempluMare tornava-se um emaranhado).
- **O bordo castanho e uma alvenaria.** As USM — WSU, MSE, UEM, USZ, ΤΣΜ nas outras linguas — tem a mesma caixa das US, com o bordo castanho em vez de vermelho.

---

## 10. Narrativa com IA

A partir da versão **5.13.106-alpha**, o painel da matriz dentro do QGIS (§2.2, «Vedi la matrice») tem dois separadores na coluna da direita: **Units** (*Unità*) — a ficha da unidade escolhida, o zoom sobre a geometria e os media, como antes — e **Narrative** (*Narrativa*), que é novo. O separador Narrative pede a uma IA que escreva a **história do sítio**, um capítulo por época, e depois permite lê-la, fazê-la validar por uma pessoa e exportá-la para HTML, DOCX ou PDF. Lê e escreve **o mesmo em.json** que o EMStudio abre, no formato da biblioteca s3dgraphy: a narrativa que vê aqui é a que o EMStudio mostra no seu separador *Narrative*.

> **Sem definições novas.** O separador não tem uma janela de configuração própria: usa a IA que já configurou noutro ponto do pyArchInit (§10.2).

> **A IA escreve rascunhos, não textos definitivos.** Cada parágrafo escrito pelo modelo continua a ser um «AI draft» (rascunho da IA) até uma pessoa o validar (§10.6), e nos documentos exportados leva a marca ⚠.

Os nomes dos separadores e dos botões do separador Narrative existem em italiano e em inglês: **estão em italiano se o QGIS estiver em italiano, em inglês com qualquer outra língua**. Aqui indicam-se sempre os dois. As entradas de menu e as janelas de diálogo do plugin (como «Vedi la matrice…» ou os três botões da §10.9) estão, pelo contrário, só em italiano; a tradução para português vem entre parênteses.

### 10.1 Abrir o separador Narrative

1. Abra o menu **Plugins → pyArchInit - Archaeological GIS Tools** e escolha a entrada **Extended Matrix → Vedi la matrice…** (Ver a matriz).
2. Escolha o **sítio**.
3. O pyArchInit exporta o sítio da base de dados para `<home>/pyarchinit_EM_folder/<sítio>.em.json` — `<home>` é `~/pyarchinit_5`, ou a pasta indicada pela variável de ambiente `PYARCHINIT_HOME` — e abre o painel **«Matrice — `<site>`»**, acoplado à direita da janela do QGIS. O nome do ficheiro é o do sítio, com os caracteres especiais substituídos por «_» (por exemplo, «Scavo 1» dá `Scavo_1.em.json`).
4. Na coluna da direita do painel, clique no separador **Narrative**.

<!-- IMMAGINE: Captura de ecrã do menu Plugins → pyArchInit - Archaeological GIS Tools com a entrada «Extended Matrix → Vedi la matrice…» -->
![Menu Vedi la matrice](images/36_extended_matrix_s3dgraphy/01_menu_vedi_matrice.png)
*Figura 1: A entrada «Extended Matrix → Vedi la matrice…» no menu do plugin*

<!-- IMMAGINE: Captura de ecrã do painel da matriz acoplado à direita, com os separadores Units e Narrative -->
![Painel com dois separadores](images/36_extended_matrix_s3dgraphy/03_pannello_due_schede.png)
*Figura 2: O painel da matriz com os separadores Units e Narrative*

O ficheiro é **um por sítio e fica no disco**: já não está numa pasta temporária. É o ficheiro que o EMStudio abre e é nele que a narrativa é escrita. Sempre que escolhe «Vedi la matrice…», o sítio é **exportado de novo da base de dados** e o ficheiro é reescrito; a narrativa que já lá estiver é mantida (§10.8).

Também pode chegar ao separador por outros dois caminhos:

- a partir da entrada **Extended Matrix → Esporta sito in em.json…** (Exportar sítio para em.json), que no fim oferece o botão «Narrativa con l'AI» (§10.9);
- a partir do botão **Vedi la matrice** da janela «Esporta Extended Matrix» da ficha UE (§2.2): abre o mesmo painel sobre o ficheiro que acabou de exportar, na pasta que escolheu.

### 10.2 Que IA é utilizada

Em cima, no separador Narrative, uma linha diz que IA vai usar: **«Model: `<model>` (`<where it comes from>`)»**, seguida do lembrete sobre o EMStudio. Se o separador não encontrar nenhuma, escreve **«No AI configured: set it in the US form with “Report” (AI provider) or with “Query AI Database”.»** (ou seja, nenhuma IA configurada: configure-a na ficha UE → relatório de IA, ou na consulta à base de dados com IA) e os botões **Generate with AI** (Gerar com IA) e **Regenerate chapter** (Regenerar capítulo) ficam desativados.

O separador lê as definições de IA **já guardadas** pelas outras janelas do pyArchInit, por esta ordem, e usa a **primeira** que tiver um modelo e — para os fornecedores remotos — a chave API:

| # | Onde se define | Como o separador lhe chama (en / it) |
|---|----------------|---------------------------------------|
| 1 | Ficha UE, botão «Report» → janela «Generatore di Report» (Gerador de relatórios), grupo «Provider AI» | Report generator of the US form / Generatore di Report della scheda US |
| 2 | Ficha UE, botão «Query AI Database» | Query AI Database / Query AI Database |
| 3 | Janela palimpsestr, botão «Report AI (analisi descrittiva)…», seletor «Provider AI» | Palimpsest report / Relazione Palimpsest |
| 4 | Janela «Generazione SQL con AI» (texto para SQL: ver o tutorial 30) | Text to SQL / Testo in SQL |

Os fornecedores são os dos seletores «Provider AI»: **OpenAI**, **Anthropic (Claude)** e **PCSS** (o serviço «LLM as a service» do centro de supercomputação de Poznań para o StratiGraph: a chave cria-se em pcss.plcloud.pl e os modelos disponíveis aparecem com «Aggiorna modelli»), remotos, com a chave API escrita no campo «API key»; **Ollama** e **LM Studio** no seu computador, sem chave. O seletor guarda a escolha assim que a altera. Se quiser outro modelo, altere-o na janela que o separador indica entre parênteses (ou numa que venha antes na lista). O separador volta a ler as definições **quando o painel se abre**: depois de as alterar, abra de novo a matriz.

### 10.3 O separador Narrative

```
┌─ Units ─┬─ Narrative ───────────────────────────────────────────────────────────────┐
│ Model: <model> (<where it comes from>) · If EMStudio has the                        │
│ file open, close it first: the last writer wins.                                    │
├─────────────────────────────────────────────────────────────────────────────────────┤
│ Presentation — to be written                                                        │
│ Early 15th century — AI draft                                                       │
│ 15th century — endorsed                                                             │
│ Modern age — AI draft, truncated                                                    │
├─────────────────────────────────────────────────────────────────────────────────────┤
│ The text of the chosen chapter, units quoted by name.                               │
├─────────────────────────────────────────────────────────────────────────────────────┤
│ Chapter 3 of 9 · 15th century  *                                                    │
│ Language of the prose: [English ▾]                                                  │
│ [Generate with AI]  [Regenerate chapter]  [Endorse…]                                │
│ [Prepare the chapters]  [Choose the media]  [Show on the map]  [Export…]            │
│ [Open in EMStudio]  [Cancel]*                                                       │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

\* A linha de progresso e o botão «Cancel» (Cancelar) só se veem enquanto a IA está a escrever. Neste diagrama, as linhas da lista são as do sítio de exemplo.

<!-- IMMAGINE: Captura de ecrã do separador Narrative com a lista de capítulos, o texto do capítulo escolhido e os oito botões -->
![Separador Narrative](images/36_extended_matrix_s3dgraphy/04_scheda_narrativa.png)
*Figura 3: O separador Narrative*

De cima para baixo:

- **a linha de estado**: o modelo em uso (§10.2) e o lembrete *«If EMStudio has the file open, close it first: the last writer wins.»* (se o EMStudio tiver o ficheiro aberto, feche-o primeiro: prevalece quem escrever por último);
- **a lista de capítulos**, uma linha por capítulo: *Título — estado*. Um ficheiro de uma versão anterior, dividido por sondagens, mostra todos os grafos: cada linha é precedida do nome do grafo entre parênteses retos, por exemplo `[Saggio A] 15th century — AI draft`;
- **o texto do capítulo escolhido**: a prosa, com as unidades citadas pelo nome — os nomes são **hiperligações**: um clique mostra a unidade no mapa (§10.10); sob o parágrafo em que uma unidade é nomeada pela primeira vez aparecem até duas fotos suas (§10.11). Se o capítulo ainda não tiver prosa, vê o respetivo marcador de posição «[to be written: …]»;
- **a linha de progresso**, só durante a geração: «Chapter 3 of 9 · 15th century» (capítulo 3 de 9 · século XV);
- **a língua da prosa** (desde a 5.13.128-alpha): a língua em que a IA escreve os capítulos e em que nascem os títulos dos capítulos novos (§10.4, «A língua»);
- **os botões**, em duas linhas.

O resultado de cada operação aparece na barra de mensagens do QGIS, com o título «Narrative».

Quando o ficheiro **ainda não tem narrativa**, a lista fica vazia e um texto diz: *«No narrative in the file: “Prepare the chapters” builds the outline (N chapters over epochs and activities), “Generate with AI” writes it.»* (nenhuma narrativa no ficheiro: «Prepare the chapters» cria o esquema, com N capítulos repartidos por épocas e atividades; «Generate with AI» escreve-o).

#### Os estados de um capítulo

| Estado (en / it) | O que significa |
|------------------|-----------------|
| **to be written** / da scrivere | O capítulo só tem o marcador de posição «[to be written: …]». |
| **AI draft** / bozza AI | Há prosa escrita pelo modelo que nenhuma pessoa validou. Basta um parágrafo: se o capítulo tiver pelo menos um parágrafo não validado, o seu estado é este, mesmo que haja outra prosa. |
| **endorsed** / convalidato | Toda a prosa da IA foi validada por uma pessoa. |
| **written** / scritto | Prosa escrita por uma pessoa (no EMStudio). |
| **truncated** / troncato | Acrescenta-se ao estado (por exemplo «AI draft, truncated»): o modelo interrompeu-se porque atingiu o limite de comprimento, e o texto acaba a meio. |

#### Os botões

| Botão (en) | Em italiano | O que faz |
|------------|-------------|-----------|
| **Generate with AI** | Genera con l'AI | Escreve, **um de cada vez**, todos os capítulos ainda «to be written» — primeiro a **Presentation**, depois os de época (e de atividade); os que já estão escritos não são alterados. Se ainda não houver narrativa, cria primeiro o esquema. Mostra o progresso e o botão **Cancel**. Ativo apenas com um ficheiro aberto e uma IA configurada. Se o ficheiro traz uma narrativa própria — por exemplo a de TempluMare, escrita no EMStudio — não acrescenta capítulos: escreve apenas os capítulos do pyArchInit ainda «to be written», se os tiver acrescentado com «Prepare the chapters» (até à 5.13.127-alpha acrescentava-os sozinho). |
| **Regenerate chapter** | Rigenera capitolo | Reescreve **o capítulo escolhido** na lista: o rascunho da IA não validado é substituído — mas só depois de o modelo ter respondido: se a chamada falhar, o rascunho anterior permanece — e os blocos já validados mantêm-se. Ativa-se quando se escolhe a Presentation (Apresentação) ou um capítulo de época ou de atividade e há uma IA configurada; para «Where it is» (Onde se encontra) fica desativado. A Presentation é a do pyArchInit: o primeiro capítulo da narrativa de um ficheiro (a introdução de TempluMare) não o é e não é regenerado. |
| **Endorse…** | Convalida… | Abre um menu com «This chapter» e «All chapters» e depois pergunta quem valida (§10.6). Ativo quando há uma narrativa. |
| **Prepare the chapters** | Prepara i capitoli | Cria **apenas o esquema** dos capítulos, sem IA: serve mesmo que não haja nenhuma IA configurada, para escrever à mão no EMStudio. Não toca na prosa já escrita e acrescenta os capítulos das épocas novas. Resultado: «Chapters prepared: N.» (capítulos preparados: N). Se o ficheiro traz uma narrativa própria, pergunta primeiro: **Only the file's chapters** (não se acrescenta nada: «The file's N chapters stay as they are: no chapter added.»), **Add pyArchInit's** (a Presentation, «Where it is», um capítulo por cada época e por cada atividade que não tenha um, a seguir aos capítulos do ficheiro, que ficam intactos) ou **Cancel**. Pergunta de cada vez, até os acrescentar. Os títulos dos capítulos novos estão na **língua da prosa**. |
| **Choose the media** | Scegli i media | Desde a 5.13.130-alpha. Para cada capítulo escolhe, entre os media das unidades de que fala — os modelos 3D, as imagens e os vídeos das fichas, e os da sua cadeia de provas (a imagem do extrator, a prancha do documento); os PDF não, são fontes —, os que se colocam **dentro do texto**, depois do parágrafo que fala deles, com uma legenda na **língua da prosa**. Com uma IA configurada, é a IA que escolhe, a **temperatura zero**, apenas entre esses media e no máximo quatro por capítulo; sem IA, ou se a resposta não se puder ler, a escolha é automática: um media por unidade, pela ordem em que o texto as nomeia, no máximo três. A escolha **fica no ficheiro** (nos dados da narrativa) e a exportação HTML usa-a sempre igual, até voltar a clicar no botão. É preciso a base de dados do projeto com os media das fichas (para TempluMare, os importados do em.json). Resultado: «Media chosen: N in M chapters (with the AI)» (media escolhidos: N em M capítulos, com a IA). Ativo quando há uma narrativa. |
| **Show on the map** | Mostra sulla mappa | Seleciona e enquadra no mapa, **todas em conjunto**, as unidades de que fala o capítulo escolhido (§10.10): as citadas na prosa ou, se o capítulo ainda não estiver escrito, todas as da sua faixa. Ativo apenas se pelo menos uma das unidades de que fala o capítulo escolhido for uma linha da ficha UE. |
| **Export…** | Esporta… | Guarda a narrativa em HTML (com o mapa interativo do sítio, §10.7), DOCX ou PDF para impressão (§10.7), com as fotos das unidades citadas quando as há (§10.11). Ativo quando há uma narrativa. |
| **Open in EMStudio** | Apri in EMStudio | Abre o em.json no EMStudio. Se o EMStudio não for encontrado, a barra de mensagens remete para a entrada de menu **Extended Matrix → Installa EMStudio…** (Instalar o EMStudio). |
| **Cancel** | Annulla | Aparece apenas durante a geração: a IA interrompe-se **depois do capítulo em curso** e o que foi escrito é guardado. |

Durante a geração, todos os botões ficam desativados, exceto **Cancel**.

### 10.4 O que a IA escreve

**Que capítulos.** O esquema é o da biblioteca s3dgraphy (o modelo «site_story»):

- Desde a **5.13.110-alpha**, a **Presentation** (Apresentação) é um capítulo canónico que a IA escreve como os outros, a partir de um briefing do sítio inteiro (ver «O briefing da Presentation» mais abaixo); antes ficava como marcador de posição. **Where it is** (Onde se encontra) é o outro capítulo canónico e fica como marcador de posição «[to be written: …]», a escrever à mão no EMStudio: nasce da posição do sítio e a biblioteca põe lá o mapa. Só existe se o grafo tiver uma posição geográfica. A IA não o gera.
- **Um capítulo por época** (período/fase) que tenha unidades, da mais antiga à mais recente. O título é o nome da época, isto é, a «Datazione estesa» (datação alargada) da periodização; se faltar, resulta um nome genérico como «Period 8 Phase 1»: preencha-a na ficha de Periodização para obter títulos legíveis. Uma unidade aparece no capítulo da época em que nasce e nos das épocas em que sobrevive.
- **Um capítulo por atividade**, se o grafo contiver grupos de atividades. Um sítio exportado da base de dados normalmente não os tem — o campo Atividade da ficha UE viaja como propriedade da unidade — e então os capítulos são os de época.

**A narrativa do ficheiro.** Um em.json do EMStudio pode chegar com uma narrativa própria: TempluMare traz 13 capítulos de Emanuel Demetrescu, em inglês, escritos por ele próprio. O pyArchInit mantém-na tal como está: os seus capítulos não são tocados, e os do modelo «site_story» só se acrescentam com **Prepare the chapters** → **Add pyArchInit's** (até à 5.13.127-alpha acrescentavam-nos também «Generate with AI» e cada exportação do sítio). Um capítulo do ficheiro ancorado a uma atividade conta como capítulo dessa atividade: em TempluMare, «Virtual Activity 2: colonnade» está ancorado à atividade VAct.03 e «Virtual Activity 4: Temple» à VAct.01, pelo que VAct.02 e VAct.04 ficam sem capítulo e o pyArchInit acrescenta um para cada uma («VAct.02 Columnade», «VAct.04 Temple»): o que há a corrigir são as âncoras do ficheiro.

**O que o modelo recebe.** Para cada capítulo de época ou de atividade, um *briefing* com, para cada unidade: nome, tipo e descrição; os campos preenchidos da ficha UE (definição estratigráfica e interpretativa, interpretação, período e fase, datação, atividade, estrutura, sondagem, divisão, setor, área); as épocas; **as relações estratigráficas** com as outras unidades (cobre, corta, preenche, encosta-se a, igual a…) com os respetivos nomes; e, se existirem, as fontes documentais ligadas. As unidades são listadas **da mais antiga à mais recente**, seguindo as relações. Acima de **80 unidades** por capítulo, o briefing é reduzido às primeiras 80. Tem também um limite de comprimento (cerca de 25 000 caracteres): acima dele, os textos longos das fichas são encurtados, as relações repetidas e as cadeias de provas são eliminadas e, se ainda não bastar, as unidades mais recentes ficam de fora. Nos dois casos, o modelo é informado de quantas unidades faltam.

**As regras.** O modelo recebe as cinco regras da biblioteca: escrever só o que o contexto sustenta (nada de datas, materiais, funções ou acontecimentos inventados); manter a incerteza (uma unidade virtual é uma hipótese, não um facto); não citar nenhuma fonte que não exista; escrever prosa contínua, sem listas nem títulos; dizer abertamente quando o contexto é demasiado pobre. São pedidos de um a três parágrafos.

**O briefing da Presentation.** A Presentation não tem unidades próprias: o modelo recebe um briefing do **sítio inteiro**, tirado do grafo e não da base de dados, com o nome do sítio; a cadeia de topónimos (país → região → província → município); os lugares da ficha UE (áreas, setores, sondagens, divisões); as épocas da mais antiga à mais recente, cada uma com quantas unidades estão presentes nela (a mesma unidade pode estar em várias épocas, pelo que a soma pode ultrapassar o total); quantas unidades há e de que tipo, e quantas relações estratigráficas; os documentos; as pessoas nomeadas nas fichas UE; e os títulos dos capítulos da história. As instruções são as da Presentation, não as cinco regras acima: pedem de dois a quatro parágrafos que digam o que é o sítio e onde fica, que épocas abrange a história, como se lê esta história (um capítulo por época e por atividade, com as unidades citadas pelo nome e os rascunhos assinalados como tal até uma pessoa os validar) e em que fontes se apoia; que use apenas o briefing, sem inventar datas nem factos, e que deixe de fora um dado que pareça estranho em vez de o comentar. A prosa vai **no início** do capítulo; as fichas das fontes (os documentos) ficam depois dela, e os marcadores de posição «[to be written: a presentation of …]» e «[to be written: how this account is to be read…]» desaparecem.

**A língua.** Desde a 5.13.128-alpha é escolhida por quem escreve, na lista pendente **Language of the prose** do separador: parte da língua da narrativa do ficheiro, se este tiver uma (TempluMare: inglês), caso contrário da do QGIS. Vale para a prosa que a IA escreve com «Generate with AI» e «Regenerate chapter» e para os títulos dos capítulos novos que «Prepare the chapters» acrescenta («Presentation», «Where it is»); os capítulos já escritos não são traduzidos, e o mesmo capítulo canónico noutra língua não é acrescentado uma segunda vez. As instruções do modelo existem em italiano e em inglês: para as outras línguas (alemão, francês, espanhol, catalão, português, romeno, grego, árabe) o modelo recebe as inglesas com o pedido de escrever nessa língua. Até à 5.13.127-alpha a prosa nascia sempre na língua da narrativa: com TempluMare, em inglês mesmo com o QGIS em italiano.

**Como é guardada.** No formato da biblioteca, o mesmo que o EMStudio lê: um nó de narrativa (`NarrativeNode`) que contém os capítulos; cada parágrafo escrito pelo modelo é um bloco «AI draft» atribuído ao **autor de IA** desse modelo; o **prompt** usado fica registado como um extrator ligado às fontes, para se poder saber o que foi pedido. As unidades citadas no texto são **menções** (`[[name]]`): no ficheiro continuam ligadas ao nó da unidade e, no separador e nas exportações, aparecem com o seu nome. Uma menção que não corresponda a nenhuma unidade do grafo é reduzida a palavras simples, sem parênteses retos.

**Custos e tempos.** O modelo é chamado **uma vez por capítulo**, incluindo a Presentation. Com um fornecedor remoto cada chamada tem um custo e um tempo de espera (nos testes com um modelo remoto, algumas dezenas de segundos por capítulo: um sítio com cerca de dez épocas demora alguns minutos); com o Ollama ou o LM Studio não se paga nada, mas os tempos dependem do computador.

### 10.5 Passo a passo

1. Abra a matriz do sítio (§10.1) e clique no separador **Narrative**. Verifique em cima **que modelo** vai usar.
2. **Feche o EMStudio** se tiver o ficheiro aberto: o pyArchInit e o EMStudio escrevem o mesmo ficheiro, e prevalece quem escrever por último.
3. Opcional: clique em **Prepare the chapters** para ver o esquema, sem IA.
4. Clique em **Generate with AI**. Acompanhe o progresso: a Presentation, se ainda estiver «to be written», vai primeiro («Chapter 1 of 9 · Presentation»), depois os capítulos de época («Chapter 3 of 9 · …»); pode continuar a usar o QGIS. No fim, a barra de mensagens diz, por exemplo, *«7 chapters generated, 1 failed: Modern age — …»* (7 capítulos gerados, 1 falhou) — com *«(cancelled)»* se cancelou — e a lista volta a carregar-se: os capítulos escritos ficam «AI draft».
5. **Leia**: escolha um capítulo após o outro e leia o texto por baixo da lista. Confronte-o com a estratigrafia: é um rascunho construído a partir dos dados da ficha UE. Para ver onde estão as unidades de que fala, clique nos respetivos nomes ou use **Show on the map** (Mostrar no mapa; §10.10).
6. Se um capítulo não convencer, escolha a sua linha e clique em **Regenerate chapter**. O novo rascunho **substitui** o anterior não validado: se quiser conservar a versão anterior, exporte-a primeiro. Se um capítulo estiver «truncated», regenere-o **antes** de validar.
7. Quando um capítulo estiver certo, clique em **Endorse…** (§10.6).
8. Clique em **Export…** para exportar para HTML, DOCX ou PDF (§10.7), ou em **Open in EMStudio** para escrever à mão «Where it is» e refinar o resto.
9. Mais tarde pode abrir a matriz de novo: a narrativa mantém-se (§10.8).

<!-- IMMAGINE: Captura de ecrã da geração em curso: a linha de progresso «Chapter 3 of 9 · …» e o botão Cancel -->
![Geração em curso](images/36_extended_matrix_s3dgraphy/05_generazione_in_corso.png)
*Figura 4: Geração em curso, com a linha de progresso e o botão Cancel*

Um capítulo que falha não impede os outros: o resumo diz quais. Para tentar de novo, basta clicar outra vez em **Generate with AI**, que escreve apenas os capítulos ainda «to be written».

### 10.6 Validar: quem assina

Validar quer dizer que uma **pessoa** assume a responsabilidade pelo texto que o modelo escreveu. Nunca acontece sozinho: nem ao gerar, nem ao guardar.

1. Clique em **Endorse…**. Abre-se um pequeno menu: **«This chapter»** (este capítulo) — ativo só se o capítulo escolhido estiver em «AI draft» — ou **«All chapters»** (todos os capítulos), isto é, todos os rascunhos da IA ainda não validados, em todos os grafos do ficheiro. A Presentation valida-se como qualquer outro capítulo: escolha-a na lista e «This chapter» valida-a sozinha.
2. Uma janela pergunta **«Who endorses? Pick an author or type a new name.»** (Quem valida? Escolha um autor ou escreva um nome novo.) A lista contém os **autores humanos já presentes no grafo** — as pessoas nomeadas na ficha UE como compilador (*schedatore*), diretor da UE e responsável pela UE — e pode escrever um nome novo, que passa a ser um novo autor do grafo.
3. A barra de mensagens diz **«N blocks endorsed by `<name>`.»** (N blocos validados pelo autor indicado), ou «Nothing to endorse.» (nada para validar). O ficheiro é guardado.

<!-- IMMAGINE: Captura de ecrã do menu Endorse… («This chapter» / «All chapters») e da janela para escolher o autor -->
![Validar](images/36_extended_matrix_s3dgraphy/06_convalida.png)
*Figura 5: Validar: o menu e a escolha do autor*

Os blocos passam de «AI draft» a «endorsed». No documento exportado, a pessoa aparece entre os responsáveis («a cura di», editado por) e o modelo como assistente («con l'assistenza di», com a assistência de), e os parágrafos validados deixam de levar a marca ⚠. Regenerar não apaga os blocos validados: uma assinatura é um ato e não se perde ao reescrever.

### 10.7 Exportar para HTML, DOCX ou PDF

Clique em **Export…**: abre-se a janela para guardar o ficheiro, com três formatos: «HTML page» (página HTML; `.html`), «Word document» (documento Word; `.docx`) e «Printable PDF» (PDF para impressão; `.pdf`). O nome sugerido é `<sítio>_narrativa`, sem extensão, na pasta do em.json: a extensão é acrescentada pelo formato escolhido no filtro da janela; uma extensão escrita à mão (`.html`, `.docx` ou `.pdf`) prevalece sobre o filtro. A barra de mensagens confirma: «Narrative exported to `<path>`» (narrativa exportada para o caminho do ficheiro).

O documento contém:

- o título da narrativa (por exemplo «Scavo archeologico — the story of the site», em português «Escavação arqueológica — a história do sítio»), os responsáveis («a cura di») e o modelo como assistente («con l'assistenza di»);
- **o índice** (desde a 5.13.129-alpha), depois do título: os capítulos — agrupados por partes quando os títulos o indicam, como em «Rilievo e analisi — Introduction» —, sob cada um os seus subtítulos e, no fim, «Sources» (Fontes). No HTML cada entrada leva ao seu capítulo; no PDF o índice tem os números de página e os capítulos são também marcadores do PDF; no Word é um índice a sério (um campo), com os títulos já escritos, que o Word atualiza com os números de página ao abrir o ficheiro (responda «Sim» quando perguntar se quer atualizar os campos; no LibreOffice: clique com o botão direito no índice → Atualizar);
- para cada capítulo, primeiro a prosa, com as unidades citadas pelo seu nome, e depois a lista das unidades do capítulo; para as unidades citadas que têm fotos, uma faixa de fotos ocupa o lugar da sua linha (§10.11);
- os **subtítulos** escritos na prosa com «### » (o TempluMare tem doze, a partir de «Past researches») tornam-se títulos, no HTML, no Word e no PDF, e o itálico escrito «\*…\*» é também itálico no Word e no PDF (desde a 5.13.129-alpha; antes imprimiam-se os sinais);
- no fim de cada capítulo, a linha **Chapter sources** (Fontes do capítulo; desde a 5.13.129-alpha): os documentos em que assentam as unidades de que o capítulo fala — seguindo os paradata: unidade → propriedade → extrator (ou combinador) → documento — e os que o próprio capítulo cita. No HTML cada fonte é um **hotspot**: ao passar o rato por cima aparece um cartão com a pré-visualização (a primeira página do PDF ou a imagem), o tipo e a descrição; ao clicar abre-se à direita um painel com o ficheiro — o PDF lê-se ali, a imagem vê-se inteira —, a hiperligação «Open the file» (Abrir o ficheiro), o caminho do original e as **leituras** que dele resultam (unidade — propriedade, com o extrator). Esc ou o × fecham o painel. O ficheiro é incorporado na página se pesar até 2 MB (25 MB ao todo); passado esse limite, o cartão e o painel mostram a pré-visualização e a hiperligação para o original, que se abre no computador que exportou a página. Os ficheiros encontram-se como os encontra a ficha: os media da linha do documento, o original ou a sua cópia na pasta das cópias reduzidas; sem uma base de dados ligada, as fontes têm título, descrição e leituras, mas não os ficheiros. No Word e no PDF a linha enumera as fontes com a sua descrição;
- **os media escolhidos** (desde a 5.13.130-alpha, no HTML) com **Choose the media**: cada um depois do seu parágrafo, com a legenda e, por baixo, a unidade e o nome do ficheiro. São hotspots como as fontes: ao passar o rato por cima aparece o cartão e ao clicar abre-se à direita o painel — a imagem inteira, o vídeo com o seu leitor e, para um **modelo 3D** (GLB), o **visualizador interativo**: o modelo gira-se com o rato ou com o dedo e faz-se zoom com a roda do rato. O visualizador usa o three.js que está dentro da página (desde a 5.13.133-alpha): funciona mesmo sem rede; antes era o model-viewer da Google, que se carregava a partir da internet. Se um modelo não se abrir no visualizador, o painel indica-o, e o ficheiro abre-se com «Open the file». As vistas grandes dos modelos são desenhadas na exportação, num processo à parte (alguns segundos a mais); os modelos GLB e os vídeos entram na página até 15 MB cada um e 60 MB ao todo. No Word e no PDF ficam as faixas de fotos das unidades citadas (§10.11);
- **as unidades do capítulo** (desde a 5.13.130-alpha, no HTML): em vez das fichas em fila da biblioteca — unidades, paradata, documentos e faixas de fotos; no capítulo «II A.D.» de TempluMare, 367 notas umas debaixo das outras, com os paradata sem dizer a que unidade pertencem —, um bloco **Units of the chapter** («104 units, 339 paradata»), com uma linha por unidade — nome, tipo, descrição — que se abre e mostra a tabela dos seus paradata: propriedade, valor e de onde vem, um documento de cada vez com os seus extratores, o documento como hotspot; e a foto ou a vista do modelo da unidade, se existir. Os documentos ficam na linha das fontes do capítulo;
- **o mapa do sítio** (desde a 5.13.115-alpha, só no HTML), numa caixa fixa: à direita nos ecrãs largos, no topo no telemóvel. Com o mapa a página alarga-se (desde a 5.13.116-alpha) e o texto mantém uma coluna legível. Em repouso mostra todas as unidades do grafo em cinzento-claro; um clique no nome de uma unidade no texto mostra **só as unidades do período desse capítulo** como contornos com o número por cima, a unidade clicada **colorida**, e enquadra o grupo; um clique no título de um capítulo faz o mesmo, sem a unidade colorida. A linha por baixo do mapa indica o período e quantas unidades; «whole site» (todo o sítio) volta à vista completa. As geometrias vêm das vistas US e USM da base de dados do projeto no momento da exportação (sítio do grafo, unidades associadas por área e número): uma unidade citada mas sem desenho tem a hiperligação e nada no mapa; sem uma base de dados ligada, o documento não tem mapa;
- **a cena 3D dos proxies** (desde a 5.13.132-alpha, só no HTML), no painel fixo do mapa: com desenhos e proxies, os separadores **Map** (Mapa) e **3D**; só com proxies — TempluMare — o painel tem apenas a vista 3D. Os proxies são os das unidades, tal como o EMStudio os desenha (unidade → propriedade «geometry» → forma → `proxies/<unidade>.glb`), obtidos da base de dados como os outros media; cada um traz a sua própria posição na cena e, postos juntos, encaixam uns nos outros. Em repouso têm as cores dos seus materiais, o código de cores EM. Um clique no nome de uma unidade no texto — agora uma hiperligação mesmo sem o mapa — destaca o seu proxy, opaco e com um contorno laranja, torna transparentes os do mesmo período e quase invisíveis os outros, e enquadra-o; um clique no título de um capítulo mostra opacos os proxies do seu período ou, para um capítulo ancorado a uma atividade, os das suas unidades; «whole site» (todo o sítio) volta a mostrar tudo. A cena gira-se com o rato ou com um dedo e faz-se zoom com a roda do rato ou com dois dedos; ao passar o rato por cima de um proxy lê-se o seu nome, e ao clicar nele seleciona-se a sua unidade, também no mapa. A legenda indica o período, quantos proxies e a unidade («no 3D proxy» (sem proxy 3D) quando não tem nenhum). Também com o teclado (desde a 5.13.133-alpha): Tab leva à cena, as setas movem a vista, + e − aproximam e afastam, Esc volta a «whole site» (todo o sítio). O three.js está dentro da página: a cena funciona mesmo sem rede. Os proxies entram na página até 15 MB cada um e 40 MB ao todo; os que ficam de fora são contados. No TempluMare: 65 proxies, 2,4 MB;
- no fim, a secção **Fonti** (fontes): os documentos em que a história assenta e a entrada «Prompt», que remete para o prompt registado no ficheiro. Desde a 5.13.129-alpha a lista inclui também as fontes dos capítulos, cada uma com a sua descrição, e no HTML são hotspots como as dos capítulos; também o são as fichas «fonte» dentro dos capítulos e os documentos citados no texto.

Algumas coisas que convém saber:

- **os rascunhos não validados entram**, cada um precedido de «⚠︎ non validato da una persona» (não validado por uma pessoa), e o cabeçalho diz quantos blocos estão neste estado. Para um documento sem marcas, valide primeiro (§10.6). No HTML o rascunho lê-se como o resto do texto, com o mesmo tipo de letra e o mesmo fundo: por cima do parágrafo fica a linha de aviso e, à esquerda, um filete âmbar. No Word e no PDF o aviso vem antes do parágrafo (no PDF, numa linha própria e sem o sinal ⚠, §10.11);
- **entram todos os capítulos**, mesmo os que ainda estão «to be written»: o respetivo marcador de posição «[to be written: …]» fica no texto;
- a prosa fica **no início** do capítulo, antes da lista das unidades; numa narrativa escrita com uma versão anterior pode ainda estar no fim, e põe-se no sítio certo exportando de novo o sítio (§10.8) ou com **Prepare the chapters** (Preparar os capítulos);
- as figuras que um autor previu no EMStudio (por exemplo a matriz de uma época) não são desenhadas pela exportação do pyArchInit: no documento fica um marcador de posição;
- o HTML é um único ficheiro, que não depende de outros (as fotos também vão incorporadas, e o mapa é um SVG dentro do ficheiro, sem bibliotecas externas: abre-se também no telemóvel sem rede); o DOCX abre-se com o Word ou o LibreOffice e requer o pacote `python-docx`, e o PDF a biblioteca ReportLab (§10.11): ambos estão entre os requisitos do plugin; desde a 5.13.129-alpha o HTML leva também incorporados os ficheiros das fontes, até 2 MB cada um e 25 MB ao todo: com muitos PDF a página pesa mais.
- os comandos LaTeX que ficam no texto — `\textit{…}`, `\emph{…}`, `\textbf{…}`, mesmo com a chaveta nunca fechada, como num título de TempluMare — tornam-se itálico e negrito na página e no índice (desde a 5.19.3-alpha); desde a 5.19.2-alpha o mapa e a cena 3D voltam também com o s3dgraphy dev143+, onde uma ficha no grafo só leva o seu `node_uuid`;

<!-- IMMAGINE: Captura de ecrã do documento HTML exportado: um capítulo com um rascunho precedido de «⚠︎ non validato da una persona» -->
![Documento HTML exportado](images/36_extended_matrix_s3dgraphy/07_documento_html.png)
*Figura 6: O documento HTML exportado, com um rascunho não validado assinalado*

### 10.8 Exportar de novo o sítio: a narrativa mantém-se

Exportar de novo o sítio a partir da base de dados — com **Vedi la matrice…**, com **Esporta sito in em.json…** ou com a janela «Esporta Extended Matrix» da ficha UE — **mantém a narrativa** que já estiver no ficheiro de destino: prosa, validações, autor de IA e prompts. As épocas que entretanto surgiram recebem um capítulo «to be written». Um aviso di-lo: **«Narrative kept from the previous file (N chapters).»** (narrativa mantida do ficheiro anterior, N capítulos). Vê-o na barra de mensagens com «Vedi la matrice…», no resumo da janela «Esporta Extended Matrix» e, com «Esporta sito in em.json…», nos detalhes da janela final.

**Um sítio importado de um em.json** (§5) tem também a narrativa do ficheiro importado, que fica memorizada na importação e volta na exportação. Desde a 5.13.128-alpha ganha a mais recente: se o ficheiro de trabalho foi guardado depois da importação — «Prepare the chapters», «Generate with AI», «Endorse…» ou o EMStudio sobre o mesmo ficheiro —, passa a sua narrativa, com o aviso de sempre; se o em.json foi importado depois, fica a importada, e um aviso di-lo: *«The previous file's narrative was not kept: the em.json imported on … is newer, and its narrative wins. Backup copy of the previous file in ….»* (a narrativa do ficheiro anterior não foi mantida: o em.json importado em … é mais recente e vale a sua narrativa; cópia de segurança do ficheiro anterior em …). Até à 5.13.127-alpha ganhava sempre a importada: os capítulos preparados e escritos no painel desapareciam na exportação seguinte, com um aviso que culpava, sem razão, a forma do ficheiro.

As **outras alterações** feitas ao ficheiro no EMStudio — posições dos nós, descrições reescritas — **não sobrevivem**, como antes: o ficheiro é regenerado a partir da base de dados. Só a narrativa é mantida.

Antes de reescrever um ficheiro que contém uma narrativa, o pyArchInit faz uma **cópia de segurança** ao lado: `<sítio>.em.json.bak` (cada nova exportação substitui a cópia anterior).

Se o ficheiro anterior estava dividido por sondagens (as versões até à 5.13.108-alpha podiam exportar um grafo por sondagem), na primeira reexportação o ficheiro novo tem **um único grafo** para todo o sítio: os grafos têm nomes diferentes e a narrativa **não pode passar** para o ficheiro novo. Um aviso di-lo: *«The previous file's narrative (graphs: …) did not travel into the new file (graphs: …): the file shape changed. Backup copy in …»* (a narrativa do ficheiro anterior, com a lista de grafos, não passou para o ficheiro novo: a forma do ficheiro mudou; cópia de segurança em …). O texto não se perde: está na cópia `.bak`, que, no entanto, é substituída pela próxima exportação de um ficheiro que contenha uma narrativa — ponha-a num lugar seguro. Se precisar da narrativa antiga, abra essa cópia (renomeando-a para um ficheiro `.em.json` com outro nome); caso contrário, gere de novo os capítulos no ficheiro novo (§10.5). A partir da 5.13.109-alpha o ficheiro tem sempre um único grafo e a narrativa passa de uma exportação para a seguinte.

Se o ficheiro anterior não puder ser lido (por exemplo, um ficheiro cuja escrita ficou a meio), a exportação continua na mesma: o ficheiro ilegível é **renomeado** para `<sítio>.em.json.broken` e um aviso diz *«The previous file cannot be read (…): its narrative, if any, was not kept.»* (o ficheiro anterior não se consegue ler e a sua narrativa, se existia, não foi mantida).

> **A narrativa não está na base de dados do pyArchInit: vive apenas no em.json.** Uma cópia de segurança da base de dados não a copia. Copie de vez em quando a pasta `pyarchinit_EM_folder`.

### 10.9 A partir da entrada «Esporta sito in em.json…»

A entrada **Extended Matrix → Esporta sito in em.json…** escreve o mesmo ficheiro `<sítio>.em.json` em `pyarchinit_EM_folder`. No fim mostra «Esportato `<path>`» (Exportado), com os totais de nós, arestas e avisos (o texto dos avisos está nos detalhes da janela), e **três botões**:

| Botão | O que faz |
|-------|-----------|
| **Apri in EMStudio** (Abrir no EMStudio) | Abre o ficheiro no EMStudio; se não estiver instalado, propõe instalá-lo. |
| **Narrativa con l'AI** (Narrativa com IA) | Aparece **só se houver uma IA configurada** (§10.2): abre o painel da matriz já no separador Narrative. |
| **Chiudi** (Fechar) | Fecha a janela. |

<!-- IMMAGINE: Captura de ecrã da janela final de «Esporta sito in em.json…» com os três botões -->
![Exportar sítio para em.json: três botões](images/36_extended_matrix_s3dgraphy/08_esporta_tre_bottoni.png)
*Figura 7: A janela final de «Esporta sito in em.json…»*

### 10.10 As unidades no mapa

A partir da versão **5.13.108-alpha**, o separador Narrative leva para o **mapa do QGIS** as unidades de que fala um capítulo, de duas maneiras:

- **Uma só unidade: clique no seu nome.** No texto do capítulo escolhido, os nomes das unidades citadas são **hiperligações**: um clique seleciona essa unidade na camada UE carregada e enquadra o mapa nela, com um lampejo. Não abre nada.
- **Todas juntas: «Show on the map»** (*Mostra sulla mappa*; Mostrar no mapa), na segunda linha de botões, entre «Prepare the chapters» (Preparar os capítulos) e «Export…» (Exportar…). Seleciona e enquadra em conjunto todas as unidades de que fala o capítulo escolhido: as citadas na prosa ou, se a prosa não citar nenhuma (por exemplo, porque o capítulo ainda não está escrito), todas as unidades da sua faixa (a época). A seleção é uma só por camada — substitui a que havia — e o enquadramento abrange todas as geometrias encontradas, que piscam.

<!-- IMMAGINE: Captura de ecrã do QGIS com as unidades do capítulo selecionadas no mapa e, em cima, a barra de mensagens «Highlighted 5 of 6 units in “US view” (7 geometries). Not drawn: 1.US9.» -->
![As unidades do capítulo no mapa](images/36_extended_matrix_s3dgraphy/09_unita_sulla_mappa.png)
*Figura 8: As unidades de que fala um capítulo, selecionadas no mapa, e a barra de mensagens*

É preciso que uma camada com as geometrias das UE já esteja carregada no projeto, por exemplo a **vista US** do pyArchInit: o separador procura-a entre as camadas carregadas, como o botão «Zoom sulla geometria» (Zoom na geometria) do separador Units (tutorial 01), reconhecendo as unidades pelos campos `sito`, `area` e `us`. **O projeto não é modificado**: não se acrescenta nenhuma camada, mudam apenas a seleção e o enquadramento do mapa. Desde a **5.13.110-alpha**, se várias camadas tiverem os mesmos campos — como a vista US (polígonos) e a vista das cotas (pontos) —, o separador tenta primeiro a geometria mais cheia: polígonos, depois linhas, depois pontos; a ordem das camadas na legenda só conta se tudo o resto for igual. Vale também para o botão «Zoom sulla geometria»: já não é preciso pôr a vista US no topo da legenda.

A barra de mensagens («Narrative») diz o que foi encontrado, por exemplo «Highlighted 5 of 6 units in “US view” (7 geometries). Not drawn: 1.US9.» (5 de 6 unidades realçadas em «US view», 7 geometrias; não desenhadas: 1.US9). O nome entre aspas é o da camada onde as unidades foram encontradas, tal como aparece no painel de camadas do QGIS; uma unidade pode ter mais do que uma geometria, pelo que as geometrias podem ser mais do que as unidades. Só se procuram as unidades que são linhas da ficha UE: um documento ou um nó de continuidade não tem geometria e não entra na contagem. Se as unidades não desenhadas forem mais de cinco, os nomes ficam pelas cinco primeiras, seguidas de «…» e do total.

Um clique num nome que não seja uma linha da ficha UE não encontra nada, e a barra de mensagens di-lo. Se nenhuma camada carregada tiver os campos para reconhecer as unidades, a mensagem di-lo: carregue a vista US (§10.13).

### 10.11 As fotos das unidades e o PDF

A partir da versão **5.13.108-alpha**, a narrativa mostra também as **fotos** das unidades de que fala — no texto do separador e nas exportações — e pode ainda ser guardada como **PDF para impressão**.

**No texto do capítulo.** Sob o parágrafo em que uma unidade é nomeada pela primeira vez aparecem **até duas miniaturas** dos seus media: são as mesmas do separador Units, lidas da pasta das miniaturas do projeto, e por baixo, em letra pequena, estão o nome da unidade e os nomes dos media. Se a unidade for nomeada de novo no mesmo capítulo, as fotos não se repetem.

**Nas exportações.** Nos três formatos, para cada unidade citada na prosa que tem imagens no disco, uma **faixa com uma ou duas fotos lado a lado** ocupa o lugar da linha de texto da unidade, com o nome da unidade como legenda: usa-se a cópia reduzida, se existir, e, se não, a miniatura. As unidades não citadas na prosa ficam como uma linha de texto. As fotos vão incorporadas no ficheiro: o HTML e o DOCX são escritos pela biblioteca s3dgraphy, o PDF pelo pyArchInit.

**O PDF para impressão.** É um documento A4 que o pyArchInit escreve com o ReportLab, no tipo de letra Cambria como os outros PDF do plugin (se o ficheiro do tipo de letra não estiver na pasta `bin` do pyArchInit, usa Helvetica). Contém o título, os responsáveis («edited by») e o modelo como assistente («with the assistance of»); no início, se houver rascunhos não validados, aparece também um aviso com o respetivo número; depois todos os capítulos, como nos outros formatos, cada um com a sua prosa — as unidades citadas escritas pelo nome, e antes de cada parágrafo não validado uma linha «non validato da una persona» (não validado por uma pessoa), sem o sinal ⚠ — seguida das fotos com a respetiva legenda e das outras unidades em letra pequena; no fim, as fontes. No rodapé estão «Generated by pyArchInit on …» (gerado pelo pyArchInit em …) com a data e o número da página.

<!-- IMMAGINE: Capturas de ecrã lado a lado: o texto de um capítulo com as miniaturas sob a primeira menção de uma unidade e uma página do PDF para impressão com a faixa de fotos e a legenda -->
![Fotos das unidades no texto e no PDF](images/36_extended_matrix_s3dgraphy/10_foto_e_pdf.png)
*Figura 9: As fotos das unidades no texto do capítulo e numa página do PDF*

**O que é preciso.** As fotos não estão no em.json: lêem-se da base de dados e das pastas do projeto. É preciso, por isso, a base de dados ligada (a matriz aberta a partir do projeto), os caminhos **Thumbnail path** e **Image resize** definidos na configuração (tutorial 01) e os ficheiros no disco; para o texto basta a pasta das miniaturas. As imagens num armazenamento remoto não se usam. Se faltar algo, não há nenhuma mensagem: as fotos simplesmente não aparecem, e a exportação resulta na mesma (§10.13).

### 10.12 Avisos

- **Feche o EMStudio antes de gerar ou validar.** Se o EMStudio tiver o ficheiro aberto, prevalece quem escrever por último.
- **Uma IA escreve apenas a partir do que encontra no grafo, e pode enganar-se.** As regras mantêm-na sob controlo, mas não a tornam infalível: leia cada capítulo antes de o validar.
- **Com um fornecedor remoto, os dados saem do seu computador.** O briefing de cada capítulo (nomes, definições, descrições e relações das unidades) e o da Presentation (nome do sítio, topónimos, lugares, épocas, documentos e nomes das pessoas nomeadas nas fichas UE) são enviados para o serviço escolhido; com o Ollama ou o LM Studio ficam locais.
- **O ficheiro é escrito no fim.** A geração guarda quando termina, mesmo que a tenha cancelado: não feche o QGIS enquanto a IA está a escrever. A gravação é segura: o ficheiro é escrito ao lado, relido, e só então substitui o verdadeiro; se algo correr mal, **o ficheiro anterior fica como estava**.
- **Não volte a abrir a matriz enquanto a IA está a escrever.** O separador continua no ficheiro anterior e avisa: *«Generation in progress: wait for it to finish, or press Cancel, before changing file.»* (geração em curso: espere que termine, ou clique em Cancel, antes de mudar de ficheiro).
- **O texto edita-se no EMStudio**, não no pyArchInit.
- A narrativa e os nós que a sustentam (autor de IA, prompts) **não aparecem no desenho da matriz**.

### 10.13 Resolução de problemas

| Mensagem (en / it) | Causa | Solução |
|--------------------|-------|---------|
| "No AI configured…" / «Nessuna AI impostata…» | Nenhuma das quatro janelas da §10.2 tem um modelo (e, para a OpenAI e a Anthropic, a chave API). | Defina o fornecedor e o modelo — e a chave — numa dessas janelas e depois **abra de novo a matriz**: o separador só volta a ler as definições quando se abre. Mesmo sem IA pode preparar os capítulos, validar, exportar e abrir o EMStudio. |
| "No narrative in the file…" / «Nessuna narrativa nel file…» | O ficheiro ainda não tem narrativa (é normal da primeira vez). | Clique em **Prepare the chapters** (esquema) ou em **Generate with AI** (esquema e prosa). O número N conta os capítulos de época e de atividade que o esquema terá (uma época sem unidades não tem nenhum); a mensagem «Chapters prepared» conta também «Presentation» e, se existir, «Where it is». «Generate with AI» escreve também a «Presentation», que N não conta: o progresso conta mais um capítulo. |
| "EMStudio is not installed…" / «EMStudio non risulta installato…» | O programa não foi encontrado no computador. | Use a entrada de menu **Extended Matrix → Installa EMStudio…** (tem este nome com qualquer língua do QGIS). |
| "truncated" / «troncato» junto ao estado | O modelo interrompeu-se no limite de comprimento e o texto acaba a meio. | Antes de validar, use **Regenerate chapter**; se voltar a acontecer, termine o capítulo no EMStudio. |
| "N chapters generated, M failed: `<title>` — `<reason>`" / «N capitoli generati, M falliti: …» | O fornecedor recusou o pedido (chave inválida, quota, modelo não disponível) ou o servidor local não responde. «the model wrote nothing» (o modelo não escreveu nada) quer dizer que a resposta veio vazia. | Elimine a causa e clique de novo em **Generate with AI**: só escreve os capítulos que ficaram «to be written». |
| "The previous file cannot be read (…)" / «Il file precedente non si legge (…)» | Na reexportação, o ficheiro existente não era um em.json legível. | A exportação continuou: o ficheiro ilegível foi conservado ao lado do novo como `….broken`, e a narrativa que continha, se existia, não passou para o ficheiro novo. Se precisar dela, recupere-a desse ficheiro ou de uma cópia de segurança. |
| "The previous file's narrative (graphs: …) did not travel into the new file…" / «La narrativa del file precedente (grafi: …) non è passata nel file nuovo…» | O ficheiro anterior estava dividido por sondagens (versões até à 5.13.108-alpha): os grafos têm nomes diferentes e a narrativa não pode passar. | O ficheiro anterior está na cópia `.bak`: abra-a se precisar da narrativa antiga, ou gere de novo os capítulos no ficheiro novo. |
| "Could not write … The previous file is intact." / «Non sono riuscito a scrivere … Il file precedente è intatto.» | A gravação falhou (disco cheio, ficheiro bloqueado, permissões). | Corrija e repita: os capítulos gerados nessa sessão não tinham sido guardados. |
| "DocX export needs python-docx — install the extra: …" (sempre em inglês) | O pacote `python-docx` não está instalado no Python do QGIS: só é necessário para o DOCX. | Instale `python-docx` (é um dos requisitos do plugin) ou exporte para HTML, que não precisa de nada. |
| "None of the loaded layers has the fields to recognise the units…" / «Nessuno dei layer caricati porta i campi per riconoscere le unità…» | O projeto aberto não tem nenhuma camada com os campos `sito`, `area` e `us` das unidades (por exemplo, a vista US do pyArchInit): o separador procura apenas entre as camadas já carregadas. | **Carregue a vista US** do pyArchInit (ou uma camada com os mesmos campos) no projeto e clique de novo no nome ou em **Show on the map** (Mostrar no mapa). O separador não acrescenta camadas por si só. Desde a 5.13.110-alpha não é preciso pô-la no topo da legenda: com os mesmos campos, o separador tenta primeiro os polígonos (§10.10). Carregada a partir da ficha UE com um estilo escolhido (janela «Style Choice», tutorial 14), a vista US traz também o número da unidade dentro de um círculo. Desde a 5.13.111-alpha, a vista das cotas (pontos), carregada a partir da ficha UE, traz também a cota (duas casas decimais) acima do símbolo. O estilo e as etiquetas da vista definem-se na janela «View styles» (entrada de menu «View styles…», tutorial 14); desde a 5.13.112-alpha, um estilo por omissão guardado aí tem precedência no carregamento. |
| Nenhuma mensagem: as fotos não aparecem no texto do capítulo nem nas exportações | As fotos lêem-se da base de dados do projeto e das suas pastas, e falta algo: a base de dados não está ligada (a matriz foi aberta sem ela), o caminho **Thumbnail path** não existe neste computador ou é um armazenamento remoto, os ficheiros não estão no disco, ou a unidade não é uma linha da ficha UE ou não tem media. | Veja o separador **Units**: se aí a unidade mostrar as suas miniaturas, vai encontrá-las também aqui. Caso contrário, abra a matriz a partir do projeto, verifique **Thumbnail path** e **Image resize** na configuração (tutorial 01) e se os ficheiros estão no computador: as imagens num armazenamento remoto não entram. A exportação resulta na mesma, sem fotos. |

---

## Referências

- Issue upstream LocationNodeGroup: https://github.com/zalmoxes-laran/s3Dgraphy/issues/5
- Repositório pyarchinit: https://github.com/pyarchinit/pyarchinit
- yEd Graph Editor: https://www.yworks.com/products/yed
- s3dgraphy library: https://github.com/zalmoxes-laran/s3Dgraphy

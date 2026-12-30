# PyArchInit - StratiGraph: Painel de Sincronizacao

> O painel e a janela da sala seguem a lingua da interface do QGIS; aqui os botoes sao citados como aparecem em portugues.

## Indice
1. [Introducao](#introducao)
2. [Aceder ao Painel](#aceder-ao-painel)
3. [Compreender a Interface](#compreender-a-interface)
4. [Exportar Bundles](#exportar-bundles)
5. [Sincronizacao](#sincronizacao)
6. [Gestao da Fila](#gestao-da-fila)
7. [Enviar um sitio para uma sala StratiGraph](#enviar-um-sitio-para-uma-sala-stratigraph)
8. [Configuracao](#configuracao)
9. [Resolucao de Problemas](#resolucao-de-problemas)
10. [Perguntas Frequentes](#perguntas-frequentes)

---

## Introducao

A partir da versao **5.0.2-alpha**, o PyArchInit inclui um painel **StratiGraph Sync** que permite a sincronizacao de dados offline-first com o StratiGraph Knowledge Graph. Este painel faz parte do projeto europeu **StratiGraph** (Horizon Europe) e implementa o fluxo de trabalho offline-first: trabalha-se localmente sem Internet, exportam-se bundles quando prontos, e o sistema sincroniza automaticamente quando a conectividade e restabelecida.

<!-- VIDEO: Introducao ao StratiGraph Sync -->
> **Tutorial em Video**: [Inserir ligacao do video de introducao StratiGraph Sync]

### Visao Geral do Fluxo de Trabalho

```
1. Trabalhar offline     2. Exportar Bundle     3. Sincronizacao auto
   (OFFLINE_EDITING)       (LOCAL_EXPORT)        (QUEUED_FOR_SYNC)
        |                      |                      |
   Entrada de dados      Exportar + Validar      Carregar quando online
   normal no PyArchInit  + Colocar em fila       com tentativa automatica
```

---

## Aceder ao Painel

O painel StratiGraph Sync esta oculto por predefinicao e pode ser alternado atraves de um botao na barra de ferramentas.

### Pela Barra de Ferramentas

1. Procurar o botao **StratiGraph Sync** na barra de ferramentas do PyArchInit -- tem um icone verde com setas de sincronizacao e a letra "S"
2. Clicar no botao para **mostrar** o painel (e um botao de alternancia assinalavel)
3. Clicar novamente no botao para **ocultar** o painel

O painel aparece como um **widget acoplavel a esquerda** na interface do QGIS. Pode arrasta-lo e reposiciona-lo como qualquer painel acoplavel do QGIS.

<!-- IMAGEM: Botao da barra de ferramentas para StratiGraph Sync -->
> **Fig. 1**: O botao StratiGraph Sync na barra de ferramentas (icone verde com setas de sincronizacao e "S")

<!-- IMAGEM: Painel acoplado no lado esquerdo do QGIS -->
> **Fig. 2**: O painel StratiGraph Sync acoplado no lado esquerdo da janela do QGIS

---

## Compreender a Interface

> **Desde a versão 5.18.1 o painel mostra apenas «Enviar o sítio para uma sala…» e o registo.** Estado, ligação, fila, «Exportar pacote», «Sincronizar agora» e «Fila…» estão ocultos: pertencem à sincronização por pacotes (bundle) da Fase 2, enquanto o nó StratiGraph troca **salas e operações**, não pacotes. As secções seguintes, até «Enviar um sitio para uma sala StratiGraph», descrevem esse mecanismo: voltará, ou será retirado, quando for decidida a sincronização entre nós.

O painel StratiGraph Sync esta dividido em varias seccoes, de cima para baixo.

### Indicador de Estado

O **indicador de estado** no topo do painel mostra o estado atual de sincronizacao dos dados. Os estados possiveis sao:

| Estado | Icone | Descricao |
|--------|-------|-----------|
| **OFFLINE_EDITING** | Lapis | Esta a trabalhar localmente, a editar dados normalmente |
| **LOCAL_EXPORT** | Pacote | Um bundle esta a ser exportado a partir dos dados locais |
| **LOCAL_VALIDATION** | Marca de verificacao | O bundle exportado esta a ser validado |
| **QUEUED_FOR_SYNC** | Relogio | O bundle foi validado e esta a aguardar carregamento |
| **SYNC_SUCCESS** | Circulo verde | A sincronizacao mais recente foi concluida com sucesso |
| **SYNC_FAILED** | Circulo vermelho | A tentativa de sincronizacao mais recente falhou |

### Indicador de Ligacao

Abaixo do indicador de estado, o **indicador de ligacao** mostra se o sistema consegue contactar o servidor StratiGraph:

| Estado | Significado |
|--------|------------|
| **Online** | O ponto de verificacao de saude esta acessivel; a sincronizacao automatica esta ativa |
| **Offline** | O ponto de verificacao de saude nao esta acessivel; os bundles serao colocados em fila |

O sistema verifica automaticamente a conectividade a cada **30 segundos** (configuravel).

### Contador da Fila

O **contador da fila** apresenta dois numeros:

- **Bundles pendentes**: Numero de bundles a aguardar carregamento
- **Bundles falhados**: Numero de bundles cujo carregamento falhou (serao tentados automaticamente)

### Ultima Sincronizacao

Mostra a **marca temporal** e o **resultado** (sucesso ou falha) da tentativa de sincronizacao mais recente.

### Botoes de Acao

| Botao | Acao |
|-------|------|
| **Exportar Bundle** | Cria um bundle a partir dos dados locais, valida-o e adiciona-o a fila de sincronizacao |
| **Sincronizar Agora** | Forca uma tentativa de sincronizacao imediata (apenas disponivel quando online) |
| **Fila...** | Abre o dialogo de gestao da fila mostrando todas as entradas |
| **Enviar o sítio para uma sala...** | Inicia sessao num no StratiGraph e leva um sitio para uma sala (ver abaixo) |

### Registo de Atividade

Na parte inferior do painel, um **registo de atividade** com deslocamento apresenta entradas com marca temporal da atividade recente, incluindo alteracoes de estado, exportacoes, validacoes e tentativas de sincronizacao.

<!-- IMAGEM: Painel completo com todas as seccoes anotadas -->
> **Fig. 3**: O painel StratiGraph Sync completo com todas as seccoes identificadas

---

## Exportar Bundles

Exportar um bundle empacota os dados arqueologicos locais num formato estruturado pronto para carregamento para o StratiGraph Knowledge Graph.

### Exportacao Passo a Passo

1. Certificar-se de que guardou todo o trabalho atual no PyArchInit
2. Abrir o painel StratiGraph Sync (se ainda nao estiver visivel)
3. Clicar no botao **Exportar Bundle**
4. O sistema executa tres operacoes automaticamente:
   - **Exportar**: Os dados locais sao empacotados num ficheiro bundle
   - **Validar**: O bundle e verificado quanto a completude e integridade dos dados
   - **Colocar em fila**: O bundle validado e adicionado a fila de sincronizacao
5. Observar o **indicador de estado** transitar por: `LOCAL_EXPORT` -> `LOCAL_VALIDATION` -> `QUEUED_FOR_SYNC`
6. O **registo de atividade** regista cada passo com uma marca temporal

### O Que Esta Incluido num Bundle

Um bundle contem todas as entidades arqueologicas que possuem UUIDs (consultar Tutorial 31 para detalhes sobre UUID). Cada entidade e identificada pelo seu `entity_uuid`, garantindo que o mesmo registo e sempre reconhecido no servidor.

<!-- IMAGEM: Botao Exportar Bundle e transicao de estado -->
> **Fig. 4**: Clicar em "Exportar Bundle" e observar as alteracoes de estado no painel

---

## Sincronizacao

### Sincronizacao Automatica

Quando o sistema deteta que esta **online** (a verificacao de saude e bem-sucedida), carrega automaticamente todos os bundles pendentes da fila. Nao e necessaria intervencao manual.

O processo de sincronizacao automatica:

1. A verificacao de conectividade e bem-sucedida (o ponto de verificacao de saude responde)
2. O indicador de ligacao muda para **Online**
3. Os bundles pendentes na fila sao carregados um a um
4. Os bundles carregados com sucesso sao marcados como `SYNC_SUCCESS`
5. A marca temporal e o resultado da **ultima sincronizacao** sao atualizados

### Sincronizacao Manual

Se pretender forcar uma tentativa de sincronizacao imediata:

1. Certificar-se de que o indicador de ligacao mostra **Online**
2. Clicar no botao **Sincronizar Agora**
3. O sistema tenta imediatamente carregar todos os bundles pendentes

O botao **Sincronizar Agora** so e eficaz quando o sistema esta online.

### Tentativa Automatica com Recuo Exponencial

Se um carregamento falhar, o sistema **nao desiste**. Em vez disso, tenta automaticamente com intervalos crescentes:

| Tentativa | Intervalo |
|-----------|-----------|
| 1.a tentativa | 30 segundos |
| 2.a tentativa | 60 segundos |
| 3.a tentativa | 120 segundos |
| 4.a tentativa | 5 minutos |
| 5.a tentativa | 15 minutos |

Isto evita sobrecarregar o servidor quando esta temporariamente indisponivel, garantindo a entrega eventual.

<!-- IMAGEM: Botao Sincronizar Agora e indicador de ligacao -->
> **Fig. 5**: O botao "Sincronizar Agora" e o indicador de estado da ligacao

---

## Gestao da Fila

O botao **Fila...** abre um dialogo detalhado onde pode inspecionar todos os bundles na fila de sincronizacao.

### Colunas do Dialogo da Fila

| Coluna | Descricao |
|--------|-----------|
| **ID** | Identificador unico da entrada na fila |
| **Estado** | Estado atual da entrada (pendente, a sincronizar, sucesso, falhado) |
| **Tentativas** | Numero de tentativas de carregamento efetuadas ate ao momento |
| **Criado** | Marca temporal de quando o bundle foi adicionado a fila pela primeira vez |
| **Ultimo Erro** | Mensagem de erro da tentativa falhada mais recente (vazio se sem erro) |
| **Caminho do bundle** | Caminho no sistema de ficheiros para o ficheiro bundle |

### Interpretar Entradas da Fila

- Entradas **Pendentes** estao a aguardar carregamento
- Entradas **Sucesso** foram carregadas e confirmadas pelo servidor
- Entradas **Falhadas** serao tentadas automaticamente; verificar a coluna **Ultimo Erro** para detalhes
- A contagem de **Tentativas** ajuda a compreender quantas vezes o sistema tentou carregar um bundle particular

### Armazenamento da Fila

A base de dados da fila e armazenada como um ficheiro SQLite em:

```
$PYARCHINIT_HOME/stratigraph_sync_queue.sqlite
```

Este ficheiro persiste entre sessoes do QGIS, de modo que os bundles pendentes nao se perdem ao fechar o QGIS.

<!-- IMAGEM: Dialogo da fila mostrando varias entradas -->
> **Fig. 6**: O dialogo de gestao da fila com entradas de bundles

---

## Enviar um sitio para uma sala StratiGraph

A partir da versao **5.14.0-alpha** o botao **Enviar o sítio para uma sala...** leva um sitio para uma *sala* de um no StratiGraph (StratiGraph Server). O grafo do sitio torna-se o conteudo da sala, onde o EMStudio, o EM Tools e as outras ferramentas do projeto o veem e trabalham nele.

![Painel StratiGraph Sync](images/32_stratigraph_sync/06_sync_panel_send_button.png)

> **Fig. 7**: O painel StratiGraph Sync com o botao **Enviar o sítio para uma sala...**

### Procedimento passo a passo

1. No painel **StratiGraph Sync**, carregar em **Enviar o sítio para uma sala...**
2. **Nó**: o endereco do no, por exemplo `https://no.example.org/em`. Fica memorizado entre sessoes. **Testar o nó** verifica o endereço antes de iniciar sessão: indica a versão e o tipo do nó (de campo ou institucional), se fala a mesma língua que este pyArchInit (formato em.json e modelo de dados; se não, é preciso atualizar quem está atrasado), se é possível iniciar sessão e que serviços oferece (Catálogo, imagens…).
3. **Sítio**: escolher o sitio. **Id da sala** e **Título da sala** sao preenchidos com o nome do sitio e podem ser alterados; o id da sala e uma so palavra, sem espacos.
4. Carregar em **Iniciar sessão...**: a pagina de acesso do no abre-se no navegador. Entrar com a sua conta e voltar ao QGIS: a linha **Identidade** mostra o nome e se pode criar salas. Se o nó tiver um cliente Keycloak dedicado ao pyArchInit, o seu nome vai na definição do QGIS `pyArchInit/stratigraph/client_id`; caso contrário usa-se o cliente que o nó indica.
5. Opcional: **Apenas plano** mostra o que seria enviado sem escrever nada no no.
6. Carregar em **Enviar o sítio**: o registo indica os nos e as arestas exportados e o resultado.

![Janela Enviar o sitio para uma sala](images/32_stratigraph_sync/07_send_site_dialog.png)

> **Fig. 8**: A janela depois do acesso e do envio do sitio de exemplo para um no de desenvolvimento: 745 operacoes aplicadas, 0 recusadas, a base de dados mantida como referencia

### O que e enviado

- O grafo do sitio inteiro, como um so grafo mesmo quando o sitio tem varias sondagens: assim as relacoes entre unidades de sondagens diferentes viajam com o resto.
- Os ficheiros citados pelo grafo sao carregados uma so vez. Enviar de novo o mesmo sitio nao duplica nada.
- **Os ficheiros de base de dados nunca sao carregados** (sqlite, spatialite, gpkg): na sala fica apenas uma referencia. Os outros sitios da base de dados ficam no seu computador.
- A palavra-passe nunca passa pelo pyArchInit: escreve-se apenas na pagina do no. O token de acesso fica em memoria e perde-se ao fechar a janela.

### Pela linha de comandos

O mesmo envio sem QGIS (sem `--dry-run` escreve de facto; sem `--token` abre o navegador para iniciar sessao):

```bash
python scripts/stratigraph_send_site.py --db ~/pyarchinit_5/pyarchinit_DB_folder/pyarchinit_db.sqlite \
    --site "Scavo archeologico" --node https://nodo.example.org/em --room scavo-2026 --dry-run
```

### Trabalhar com uma sala que ja tem dados

Quando na sala trabalham tambem outros (EMStudio, StratiField, EM Tools), depois de iniciar sessao:

1. **Comparar com a sala** compara o sitio com a sala nos dois sentidos, sem escrever nada: o que a sala tem de novo para o pyArchInit (unidades novas, definicoes alteradas, relacoes) e o que o pyArchInit acrescenta a sala.
2. **Enviar as alterações** envia para a sala o trabalho feito aqui: unidades e relações novas, campos alterados aqui, relações retiradas aqui. O que mudou só na sala não é tocado; um campo alterado dos dois lados é um conflito e só é mostrado (ver «Sincronização com memória»).
3. **Trazer da sala** traz a sala para as fichas do pyArchInit (UE, definicoes, periodizacao, relacoes), reconhecendo cada ficha pelo seu identificador. Se o pull retirasse relacoes locais que a sala nao conhece, a janela enumera-as e pede confirmacao.

Com **Trazer da sala** tambem se pode reconstruir um sitio numa base de dados que nao o tem: as unidades voltam com numero, tipo, definicoes e periodizacao. As unidades de continuidade (CON) nao viajam: o pyArchInit regenera-as com **Genera continuita**.

A sala recebe a ficha UE inteira, nao apenas os campos do grafo: descricao, interpretacao, cor, consistencia, cotas, medidas, sondagem, compartimento, quadricula, sector, os campos de alvenaria (USM). Uma ficha reconstruida a partir de uma sala e igual a original; as relacoes mudam apenas na escrita (com area e sitio). Uma sala enviada com uma versao anterior do pyArchInit tem apenas os campos do grafo: a comparacao mostra muitos campos diferentes; basta um novo **Enviar o sítio** para a completar.

**Desde a versão 5.34.0-alpha** os campos da ficha chegam às salas novas como nós do grafo, como pede a Extended Matrix; uma sala preenchida com uma versão anterior mantém a sua forma e continua a ser usada. As relações voltam na língua do sítio mesmo numa base de dados vazia: antes passavam a italiano. **Todos os que trabalham na mesma sala devem usar a mesma versão, 5.34.0-alpha ou posterior**: com a 5.33.5, por exemplo, não se vê uma nota de documentação como «Est. 77». As marcas de documentação das linhas DOC, Extractor e Combinar não chegam a uma base de dados vazia.

Tudo isto vale tanto para SQLite como para PostgreSQL. Para reconstruir um sitio basta uma base de dados do pyArchInit criada e vazia, aberta no pyArchInit: **Trazer da sala** preenche-a (sitio, fichas, periodizacao, relacoes, media). As relacoes tem sempre quatro elementos: tipo, UE, area, sitio.

![Comparacao com a sala](images/32_stratigraph_sync/08_compare_with_room.png)

> **Fig. 9**: A comparacao com uma sala em que se trabalhou tambem no EMStudio: uma UE nova e uma definicao revista na sala, uma UE nova do pyArchInit para enviar

### Fotografias e media na sala

As fotografias, os videos, os modelos 3D e os documentos ligados as fichas UE viajam com o sitio, nos dois sentidos. Os ortofotomapas e os outros raster ficam de fora: sao camadas do QGIS, nao media do pyArchInit.

- **Enviar o sítio** e **Enviar as alterações** carregam cada ficheiro no deposito da sala uma unica vez: um ficheiro que a sala ja tem (mesmo conteudo) nao e reenviado. Se o original ja nao esta no disco, usa-se a copia da pasta Resize.
- **Trazer da sala** descarrega os media novos para a pasta `stratigraph_media/<sala>` da home do pyArchInit, cria miniatura e copia como ao carregar um ficheiro a partir da ficha e liga-os a sua UE, com descricao e etiquetas. Um media que a base de dados ja tem (reconhecido pelo seu identificador) nao e descarregado de novo: verifica-se apenas a ligacao.
- Os media de achados, ceramica, sepulturas e estruturas ficam por agora locais: a janela conta-os.

![Uma fotografia nova enviada a sala](images/32_stratigraph_sync/09_room_media.png)

> **Fig. 10**: Uma fotografia acrescentada a UE 3 depois do envio do sitio: a comparacao encontra-a e Enviar as alterações carrega o ficheiro e a sua ligacao

### Proveniência dos media: autor, licença, data

Cada ficheiro chega à sala com a sua ficha de proveniência (perfil `em-bucket-dtc/1`): quem o fez, com que licença, quando. Nada se preenche media a media: define-se uma vez por sítio, e o arrastar e largar continua como sempre.

1. Na **ficha Sítio** (ou na janela da sala) carrega em **Proveniência dos media…** e indica o **fotógrafo predefinido** (com o ORCID, se existir) e a **licença** do sítio, por exemplo `CC-BY-4.0`. **Aplicar agora aos media sem valores** escreve-os logo nos media que não os têm.
2. No envio, cada media sem valores próprios recebe os do sítio. O **autor** e a **data** escritos pela câmara (EXIF) têm prioridade; uma fotografia sem data recebe a da ficha UE, e a ficha declara-o. Os valores usados são escritos no media, para que uma licença alterada depois não mude a dos ficheiros já depositados.
3. As exceções (fotografias de um colega, imagens de arquivo) corrigem-se no **Media Manager**: seleciona as miniaturas, botão direito, **Proveniência dos media…**. Só os campos preenchidos são escritos. Para uma imagem descarregada indica o URL ou o DOI: é declarada como «descarga».
4. As plantas de escavação seguem como desenhos de campo, com a licença do sítio e a data da planta (ou da ficha UE).

Se o sítio não tiver licença, **Enviar o sítio** avisa antes de começar: sem licença o nó recusa a ficha, e esses ficheiros chegam sem proveniência. **Trazer da sala** relê do nó o autor, a licença e a data dos media novos e escreve-os na base de dados. Num nó com s3dgraphy 1.6.0.dev195 ou posterior, o autor sem ORCID é registado pelo nome; num nó mais antigo fica como nome na nota do lote.

**Corrigir a proveniência no nó** (janela da sala, depois de entrar): o que o nó já recebeu não muda se voltares a enviar o mesmo ficheiro. Se mudares na base de dados a licença ou o autor de um media já depositado, ou acrescentares um ORCID, este botão compara a base de dados com o nó, mostra media a media o que mudaria e, se confirmares, envia um ato de atribuição assinado por ti com a data de hoje. Só se corrigem os campos preenchidos: um campo vazio não retira nada no nó. Num nó anterior a dev195 um autor sem ORCID não pode ser corrigido, e a janela di-lo.

### Sincronização com memória

Depois do primeiro **Trazer da sala** (ou do primeiro **Enviar o sítio**) o pyArchInit lembra-se da sala tal como era nesse momento: a *base* comum, guardada na pasta `stratigraph_rooms` da home do pyArchInit, uma por base de dados, sítio e sala. A partir daí:

- a comparação lê da sala **só as novidades** desde a última sincronização, não o documento inteiro;
- cada diferença tem um autor: **alterado aqui** (envia-se), **alterado na sala** (trá-lo o «Trazer»), **alterado dos dois lados** (conflito, mostrado com os dois valores), **retirado na sala** (retira-se também aqui), **retirado aqui** (envia-se);
- **Trazer da sala** nunca sobrescreve em silêncio trabalho ainda não enviado: se houver alterações locais, conflitos, relações retiradas aqui, a janela lista-os e aconselha enviá-los primeiro. Num conflito confirmado ganha o valor da sala.
- os campos que o pyArchInit **calcula** (ordem estratigráfica, código de período, datação) nunca são alterações nem conflitos: no fim do trazer o pyArchInit recalcula-os sozinho, como os botões da ficha UE;
- **as relações são um conjunto**: as acrescentadas aqui e ainda não enviadas mantêm-se depois do trazer, juntamente com as que outros acrescentaram na sala;
- se confirmar um trazer que substitui valores locais, esses valores **não se perdem**: **Repor os valores substituídos** repõe-nos, e voltam a ser alterações a enviar.

As unidades que o trazer deixa de fora de propósito (as continuidades CON geradas e os seus media) ficam na sala e não contam como remoções. Funciona da mesma forma com SQLite e PostgreSQL.

![Comparação a três vias](images/32_stratigraph_sync/10_three_way_compare.png)

> **Fig. 11**: A comparação depois de uma sincronização: um campo alterado aqui a enviar, um alterado na sala a trazer, um conflito no mesmo campo


### O que mudou na sala

O botão **O que mudou na sala** (janela da sala, depois de entrar) mostra as alterações que chegaram à sala **depois do teu último «Enviar o sítio» ou «Trazer da sala»**, escritas como se lê uma ficha:

- em cima, quantas **alterações**, em quantas **unidades**, de quantas **pessoas**, e quem escreveu (tu, ou o nome de um colega se o nó o conhecer, caso contrário o seu ORCID) com a hora da última alteração;
- **um cartão por unidade** (US 2 · área 1): para cada campo o nome da ficha UE, o **valor anterior riscado → o valor novo a negrito**, quem e quando; as relações como vozes da ficha («＋ US 6 cobre US 8»); as fotos acrescentadas; as unidades novas;
- para cada alteração um estado colorido: **Por descarregar** (aqui ainda está o valor anterior), **Já na tua base de dados**, **Alterado também por ti** (aqui há um terceiro valor, mostrado por baixo: «na tua agora: …»).

A janela só lê: não escreve nada, nem aqui nem no nó. Para trazer as alterações para a tua base de dados: **Comparar com a sala** e depois **Trazer da sala**. As alterações técnicas do grafo (lugares, atos, plantas, ligações) são contadas no fim, sem serem listadas. Se o nó já não guarda as operações desde então, a janela diz-o: vale então a comparação completa.

![O que mudou na sala](images/32_stratigraph_sync/11_room_changes.png)

> **Fig. 12**: A janela «O que mudou na sala»: três unidades, um conflito na cor, uma relação acrescentada

### Resultado do envio, ficha a ficha

Depois de **Enviar o sítio** ou **Enviar as alterações**, o registo diz quantas operações a sala aceitou. Se algo não correu como esperado, abre-se à parte a tabela **Resultado do envio, ficha a ficha**: cada linha dá a ficha (US 12), o quê (um campo, uma relação, uma ficha nova), o resultado e porquê. Por exemplo: *a sala tem um valor mais recente*, *a ficha já não está na sala*, *língua não válida*, *o teu perfil não pode escrever isto na sala*. Também aparecem os campos em que **o teu valor substituiu o de um colega**, com quem, quando e o valor que já não está. As operações que a sala já tinha são apenas contadas. **Copiar a tabela** põe-na na área de transferência, para colar numa folha de cálculo ou numa mensagem.

O que a sala não aceitou continua a ser uma alteração local: volta a aparecer no próximo **Comparar com a sala**.

### Sem rede ou com o acesso expirado

O trabalho está sempre na base de dados; a sala é apenas o seu destino. Se o nó não responde (sem rede, nó desligado), a janela di-lo, mantém o acesso e marca a sala **em espera**: continua-se a registar. Se o nó já não aceita o acesso, a janela termina a sessão e pede para iniciar sessão de novo. Em ambos os casos não se perde nada e não há nada a refazer: quando a rede volta, **Comparar com a sala** encontra as alterações por enviar.

O painel StratiGraph lista sob o seu botão as salas em espera e, quando a ligação volta, escreve-o no registo de atividade. A marca desaparece na primeira troca bem-sucedida com a sala.

### Pesquisar no Catálogo do nó

O **Catálogo** é a lista dos estudos publicados num nó StratiGraph. Na janela da sala, **Pesquisar no Catálogo…** abre uma janela que já procura o nome do sítio; podem mudar-se o texto (títulos, autores e lugares), a licença, o tipo (sítio ou paisagem) e a vista (lista ou **por gémeo digital**: uma campanha ao lado da outra sobre o mesmo monumento). Para cada estudo a tabela mostra código, título, lugar, datas, autores com ORCID, licença e **quem o vê**.

- **Ler no navegador** abre o estudo como narrativa, na página do Catálogo.
- **Descarregar em.json…** guarda o estudo, o ficheiro que o EMStudio, o EM Tools e o pyArchInit abrem.
- **Importar para o pyArchInit…** descarrega-o e abre a importação em.json do pyArchInit com esse ficheiro e o nome do sítio já proposto: **Anteprima** (pré-visualização) e depois **Applica** (aplicar). Fotos e modelos 3D ficam no nó.

**Gémeos digitais** consulta o registo do Catálogo: já existe um gémeo digital do que estás a escavar? O registo sugere, nunca obriga, e diz que registos consultou. Depois de iniciar sessão, a janela da sala pergunta sozinha e, se o Catálogo conhece um gémeo parecido com o sítio, escreve-o no registo.

Quem vê o quê é o Catálogo que decide. Sem sessão só se veem os estudos públicos; depois de **Iniciar sessão** na janela da sala veem-se também as fichas dos estudos restritos, mas o conteúdo de um estudo não público só abre a quem tem um papel na sua sala. A janela diz em qual dos dois casos estás.

### Geometrias: sítio, sondagens, áreas e cortes

Com o sítio viajam também os desenhos das camadas SIG do pyArchInit, como pegadas no seu próprio sistema de referência: o polígono do **sítio** (`pyarchinit_siti_polygonal`), as **sondagens** (`pyarchinit_sondaggi`), **áreas e sectores** (`pyarchinit_ripartizioni_spaziali`) e os **cortes**, ou seja as UE negativas (`pyunitastratigrafiche`). Partem do SQLite e do PostGIS.

**Trazer da sala** volta a escrevê-los nas camadas, SpatiaLite ou PostGIS, no sistema de referência da camada: um elemento que falta é acrescentado, um igual não é tocado, e um elemento **desenhado aqui de outra forma fica como está** e é assinalado: o trazer nunca sobrescreve um desenho local.

Ortofotomapas e rasters ficam no QGIS.

### Plantas de escavação: os polígonos das UE positivas

Os polígonos das UE positivas não são a geometria da unidade (para o Extended Matrix é o modelo 3D) mas a sua **documentação**: viajam como **plantas de escavação**, na forma acordada com a equipa do s3dgraphy.

- O sítio tem **um só documento**, «Piante di scavo · *sítio*», que fica aberto enquanto a escavação continua.
- Cada **planta** é o conjunto dos polígonos desenhados para uma UE numa data, na camada das UE ou na das USM. Na sala é um modelo de representação documental (RMDoc) do documento, ligado à sua UE.
- A geometria é um **ficheiro GeoJSON** com o seu sistema de referência, um por planta, carregado no armazém da sala como as fotografias. O grafo só leva o nó, as suas ligações e o endereço do ficheiro.

**Enviar o sítio** envia as plantas com as fichas. **Trazer da sala** descarrega as que faltam aqui e escreve-as nas camadas `pyunitastratigrafiche` e `pyunitastratigrafiche_usm`, com as suas colunas (tipo, desenhador, data…). Uma planta que já existe aqui, igual ou diferente, nunca é tocada: a diferente é assinalada no registo. Um polígono desenhado sobre uma UE que as fichas não têm fica de fora, e o registo di-lo.

As plantas são documentação, não fichas: nunca aparecem entre as alterações a enviar. Uma planta nova desenhada aqui chega à sala com um novo **Enviar o sítio**.

### Problemas frequentes

| Mensagem | O que fazer |
|----------|-------------|
| `401` ou sessao expirada | A sessao renova-se sozinha enquanto se trabalha; se expirou por completo (muitas horas sem uso) clique de novo em **Iniciar sessão...** |
| ⚠ «O número … pertence a várias unidades» | Na mesma área duas unidades têm o mesmo número e tipo diferente: as relações indicam a unidade só com número, área e sítio, por isso na sala chegam às duas. Renumerar uma delas antes de enviar |
| `403` / *may create rooms: False* | A conta nao tem um papel na sala ou nao pode criar salas: perguntar ao administrador do no |
| `CERTIFICATE_VERIFY_FAILED` | O no usa um certificado local (no de desenvolvimento ou de campo): instalar a sua CA no computador, ou usar `--ca-file` na linha de comandos |
| `409 ... already declared` | A sala existe e pertence a outro utilizador: escolher outro id |

---

## Configuracao

### URL de Verificacao de Saude

O sistema utiliza um URL de verificacao de saude para determinar a conectividade com o servidor StratiGraph. Pode configura-lo nas definicoes do QGIS:

| Definicao | Chave | Predefinicao |
|-----------|-------|-------------|
| URL de verificacao de saude | `pyArchInit/stratigraph/health_check_url` | `http://localhost:8080/health` |

Para alterar o URL de verificacao de saude:

1. Abrir **QGIS** -> **Definicoes** -> **Opcoes** (ou utilizar a consola Python do QGIS)
2. Navegar ate as definicoes do PyArchInit ou definir atraves de:

```python
from qgis.core import QgsSettings
s = QgsSettings()
s.setValue("pyArchInit/stratigraph/health_check_url", "https://seu-servidor.exemplo.com/health")
```

### Intervalo de Verificacao

O intervalo predefinido de verificacao de conectividade e de **30 segundos**. Este tambem pode ser configurado atraves de QgsSettings.

---

## Resolucao de Problemas

### O painel nao aparece

- Certificar-se de que esta a utilizar o PyArchInit versao **5.0.2-alpha** ou posterior
- Verificar que o botao StratiGraph Sync na barra de ferramentas esta visivel
- Tentar alternar o botao desligado e ligado novamente
- Verificar **Vista** -> **Paineis** no QGIS para ver se o widget acoplavel esta listado

### O indicador de ligacao mostra sempre "Offline"

- Verificar que o servidor StratiGraph esta em execucao e acessivel
- Verificar o URL de verificacao de saude nas definicoes (predefinicao: `http://localhost:8080/health`)
- Testar o URL manualmente num navegador ou com `curl`:

```bash
curl http://localhost:8080/health
```

- Se o servidor estiver noutra maquina, certificar-se de que nao existem regras de firewall a bloquear a ligacao

### A exportacao de Bundle falha

- Certificar-se de que a base de dados esta ligada e acessivel
- Verificar que os registos tem UUIDs validos (Tutorial 31)
- Verificar o registo de atividade para mensagens de erro especificas
- Garantir espaco em disco suficiente para o ficheiro bundle

### A sincronizacao falha repetidamente

- Verificar a coluna **Ultimo Erro** no dialogo da Fila para detalhes
- Causas comuns:
  - Servidor temporariamente indisponivel (o sistema tentara automaticamente)
  - Problemas de conectividade de rede
  - Servidor rejeitou o bundle (verificar registos do servidor)
- Se um bundle falhar consistentemente apos muitas tentativas, considerar re-exporta-lo

### Problemas com a base de dados da fila

- A base de dados da fila encontra-se em `$PYARCHINIT_HOME/stratigraph_sync_queue.sqlite`
- Se estiver corrompida, pode elimina-la com seguranca -- os bundles pendentes serao perdidos, mas pode re-exporta-los
- Faca copia de seguranca deste ficheiro se precisar de preservar o estado da fila

---

## Perguntas Frequentes

### Preciso de Internet para utilizar o PyArchInit?

**Nao.** O PyArchInit e totalmente funcional offline. O painel StratiGraph Sync apenas trata da sincronizacao com o servidor StratiGraph. Pode trabalhar inteiramente offline e exportar/sincronizar quando estiver pronto.

### O que acontece se eu fechar o QGIS com bundles pendentes?

Os bundles pendentes sao guardados na base de dados da fila e estarao disponiveis quando reiniciar o QGIS. O sistema retomara a sincronizacao automaticamente quando a conectividade for restabelecida.

### Posso exportar varios bundles?

Sim. Cada vez que clicar em "Exportar Bundle", um novo bundle e criado e adicionado a fila. Varios bundles podem ser colocados em fila e serao carregados sequencialmente.

### Como sei se os meus dados foram sincronizados?

Verifique o indicador de **ultima sincronizacao** no painel para o resultado mais recente. Tambem pode abrir o dialogo **Fila...** para ver o estado de cada bundle individual.

### O StratiGraph Sync funciona com PostgreSQL e SQLite?

Sim. O sistema de sincronizacao funciona com ambos os backends de base de dados suportados pelo PyArchInit. Os bundles sao exportados num formato independente da base de dados.

### Qual e a relacao entre UUIDs e sincronizacao?

Os UUIDs (Tutorial 31) fornecem os identificadores estaveis que tornam a sincronizacao possivel. Cada entidade num bundle e identificada pelo seu UUID, permitindo que o servidor faca a correspondencia, criacao ou atualizacao correta dos registos.

---

*Documentacao PyArchInit - StratiGraph Sync*
*Versao: 5.0.2-alpha*
*Ultima atualizacao: fevereiro de 2026*

---

## Animacao Interativa

Explore a animacao interativa para saber mais sobre este topico.

[Abrir Animacao Interativa](../../animations/stratigraph_sync_animation.html)

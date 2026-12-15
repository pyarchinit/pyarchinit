# PyArchInit - Guia de Configuracao

## Indice
1. [Introducao](#introducao)
2. [Aceder a Configuracao](#aceder-a-configuracao)
3. [Separador Parametros de Ligacao](#separador-parametros-de-ligacao)
4. [Separador Instalacao da BD](#separador-instalacao-da-bd)
5. [Separador Ferramentas de Importacao](#separador-ferramentas-de-importacao)
6. [Separador Graphviz](#separador-graphviz)
7. [Separador PostgreSQL](#separador-postgresql)
8. [Separador Ajuda](#separador-ajuda)
9. [Separador FTP para Lizmap](#separador-ftp-para-lizmap)
10. [Workspace de Paradata (apenas PostgreSQL)](#workspace-de-paradata-apenas-postgresql)

---

## Introducao

A janela de configuracao do PyArchInit permite definir todos os parametros necessarios para o correto funcionamento do plugin. Antes de comecar a documentar uma escavacao arqueologica, e necessario configurar corretamente a ligacao a base de dados e os caminhos dos recursos.

> **Video Tutorial**: [Inserir ligacao de video para introducao a configuracao]

---

## Aceder a Configuracao

Para aceder a configuracao:
1. Abrir o QGIS
2. Menu **PyArchInit** -> **Config**

Ou, na barra de ferramentas do PyArchInit, clicar no icone de **Definicoes**.

![Aceder a configuracao](images/01_configurazione/01_menu_config.png)
*Figura 1: Aceder a janela de configuracao a partir do menu PyArchInit*

![Barra de ferramentas PyArchInit](images/01_configurazione/02_toolbar_config.png)
*Figura 2: Icone de configuracao na barra de ferramentas*

---

## Separador Parametros de Ligacao

Este e o separador principal para configurar a ligacao a base de dados.

![Separador Parametros de Ligacao](images/01_configurazione/03_tab_parametri_connessione.png)
*Figura 3: Separador Parametros de Ligacao - Vista completa*

### Seccao Definicoes da BD

| Campo | Descricao |
|-------|-----------|
| **Database** | Selecionar o tipo de base de dados: `sqlite` (local) ou `postgres` (servidor) |
| **Host** | Endereco do servidor PostgreSQL (ex.: `localhost` ou IP do servidor) |
| **DBname** | Nome da base de dados (ex.: `pyarchinit`) |
| **Port** | Porta de ligacao (predefinicao: `5432` para PostgreSQL) |
| **User** | Nome de utilizador para a ligacao |
| **Password** | Palavra-passe do utilizador |
| **SSL Mode** | Modo SSL para PostgreSQL: `allow`, `prefer`, `require`, `disable` |

![Definicoes da BD](images/01_configurazione/04_db_settings.png)
*Figura 4: Seccao Definicoes da BD*

#### Escolha da Base de Dados

**SQLite/Spatialite** (Recomendado para utilizador unico):
- Base de dados local, sem necessidade de servidor
- Ideal para projetos individuais ou pequenos
- O ficheiro `.sqlite` e guardado na pasta `pyarchinit_DB_folder`

![Configuracao SQLite](images/01_configurazione/05_config_sqlite.png)
*Figura 5: Exemplo de configuracao SQLite*

**PostgreSQL/PostGIS** (Recomendado para equipas):
- Base de dados em servidor, acesso multiutilizador
- Requer PostgreSQL com extensao PostGIS instalada
- Suporta gestao de utilizadores e permissoes
- Ideal para grandes projetos com varios operadores

**Se o servidor nao responder** (desligado, rede ou VPN em baixo), o pyArchInit espera no maximo **10 segundos** e depois indica que a ligacao falhou, em vez de deixar o QGIS bloqueado. Numa rede lenta o limite pode ser aumentado: no QGIS, **Configurações → Opções → Sistema → Ambiente**, acrescente a variavel `PGCONNECT_TIMEOUT` com o numero de segundos (por exemplo `30`) e reinicie o QGIS.

![Configuracao PostgreSQL](images/01_configurazione/06_config_postgres.png)
*Figura 6: Exemplo de configuracao PostgreSQL*

> **Video Tutorial**: [Inserir ligacao de video para configuracao da base de dados]

### Seccao Definicoes de Caminhos

| Campo | Descricao | Botao |
|-------|-----------|-------|
| **Thumbnail path** | Caminho para guardar miniaturas de imagens | `...` para navegar |
| **Image resize** | Caminho para imagens redimensionadas | `...` para navegar |
| **Logo path** | Caminho para logotipo personalizado para relatorios | `...` para navegar |

> **No primeiro arranque os dois caminhos preenchem-se sozinhos.**
> pyArchInit cria `pyarchinit_Thumbnails_folder` (as miniaturas) e
> `pyarchinit_Resize_folder` (as imagens redimensionadas) dentro da pasta
> de dados, escreve os dois caminhos nos campos acima e desenha la os
> media da base de dados de exemplo: **tres por registo** em UE, ceramica,
> materiais, tumulos, estruturas e UT. Sao marcadores, e dizem-no na
> propria imagem. **Se ja preencheste os dois campos nao sao tocados**,
> nem quando apontam para um `webdav://`.

![Definicoes de Caminhos](images/01_configurazione/07_path_settings.png)
*Figura 7: Seccao Definicoes de Caminhos*

#### Caminhos Remotos Suportados

O PyArchInit tambem suporta armazenamento remoto:
- **Google Drive**: `gdrive://pasta/caminho/`
- **Dropbox**: `dropbox://pasta/caminho/`
- **Amazon S3**: `s3://bucket/caminho/`
- **Cloudinary**: `cloudinary://cloud_name/pasta/`
- **WebDAV**: `webdav://servidor/caminho/`
- **HTTP/HTTPS**: `https://servidor/caminho/`

![Armazenamento Remoto](images/01_configurazione/08_remote_storage.png)
*Figura 8: Exemplo de configuracao de armazenamento remoto*

> **Configurar media em WebDAV.** Para utilizar um servidor WebDAV como armazenamento de imagens:
>
> 1. **Credenciais** — dialogo **Remote Storage Config**, separador **WebDAV**: introduza o *Nome de utilizador* e a *Palavra-passe*.
> 2. **Verify SSL** (mesmo separador) — se o servidor utilizar um **certificado autoassinado** (tipico de servidores num endereco IP simples ou numa porta HTTPS nao padrao), defina **"Verify SSL" → No (Self-signed certificates)**: com a verificacao ativa contra um servidor autoassinado, a ligacao falha silenciosamente. Para servidores com um certificado valido (ex.: Nextcloud/ownCloud) deixe-a em **Yes (Verify certificates)**, que e a predefinicao.
> 3. **Caminhos** — nos campos **Thumbnail path** e **Thumbnail resize** utilize o formato `webdav://servidor:porta/pasta/` (ex.: `webdav://192.0.2.10:5006/pyarchinit_media/thumb_resize/`).
> 4. **Reinicie o QGIS** apos guardar para que as novas definicoes de armazenamento tenham efeito.

### Pasta de dados do pyArchInit 5 (`~/pyarchinit_5`)

O pyArchInit 5 guarda todos os seus dados de trabalho — `config.cfg`, bases de dados, exportacoes, copias de seguranca, paradata e a pasta `bin/` com as ferramentas de IA — numa pasta dedicada no diretorio pessoal: **`~/pyarchinit_5/`**.

Esta pasta e independente do pyArchInit classico, que continua a usar **`~/pyarchinit/`**. As duas versoes portanto **nao** partilham dados, pelo que e possivel executar o pyArchInit 5 enquanto a instalacao anterior e as suas bases de dados ficam intactas.

**Primeiro arranque — copia dos dados existentes.** Da primeira vez que o pyArchInit 5 e iniciado, se `~/pyarchinit_5` ainda nao existir mas for encontrada uma instalacao anterior de `~/pyarchinit`, aparece um dialogo a perguntar se a configuracao e as bases de dados devem ser copiadas para a nova pasta:

- Escolha **Sim** para copiar `pyarchinit_DB_folder` (ou seja, `config.cfg` e as bases de dados SQLite) para `~/pyarchinit_5`, de modo a poder continuar a trabalhar imediatamente com os dados existentes.
- A **pasta `bin/` nao e copiada**, porque contem assets de IA de grande dimensao (ambientes virtuais SAM e ceramica, modelos CLIP, indices FAISS, ficheiros de chaves API). Recrie-os executando de novo as funcoes de IA correspondentes, ou copie manualmente `~/pyarchinit/bin` para `~/pyarchinit_5/bin`.
- Se escolher **Nao**, o pyArchInit 5 cria simplesmente uma nova estrutura de pastas vazia, como numa instalacao limpa.

> **Novidade 5.13.16-alpha — primeiro arranque mais claro.**
> - A pergunta "copiar a configuracao e as bases de dados para a nova pasta `~/pyarchinit_5`?" aparece agora sempre em primeiro plano, a frente de qualquer janela. Antes, sobretudo no Windows, podia ficar escondida atras do QGIS ou do ecra de arranque (splash) e o arranque parecia bloqueado. Responda **Sim** ou **Nao** para continuar.
> - Enquanto os pacotes Python em falta sao instalados, o ecra de arranque do pyArchInit fica em primeiro plano com uma barra de progresso que mostra o pacote n de N, a percentagem e o tempo decorrido. A instalacao pode demorar varios minutos: nao feche o QGIS. No Windows nao se abrem janelas de consola durante a instalacao.

> **Novidade 5.13.17-alpha — QGIS 4 e varias versoes do QGIS no mesmo computador.**
> - Os pacotes Python do pyArchInit sao instalados com o Python do QGIS que esta a usar (por exemplo Python 3.12 no QGIS 4). Antes, com o QGIS 3 e o QGIS 4 instalados em conjunto no macOS, eram instalados para o Python do QGIS 3 e o QGIS 4 parava com o erro `No module named 'psycopg2._psycopg'`.
> - Se a pasta do plugin contiver pacotes instalados para outro Python (por exemplo um perfil do QGIS 3 copiado para o QGIS 4), no arranque o pyArchInit move-os para a pasta `ext_libs_cp39` (o nome indica a versao do Python) e reinstala os que sao necessarios: da primeira vez pode demorar alguns minutos, com o progresso no ecra de arranque (splash). A mensagem aparece no painel de registos (log) do QGIS, separador "PyArchInit".
> - As pastas `ext_libs_cp…` podem ser eliminadas. Se usar o mesmo plugin a partir de duas versoes do QGIS, o pyArchInit volta a colocar no lugar a pasta certa em vez de reinstalar.

**Localizacao personalizada (avancado).** Para usar uma pasta de dados diferente, defina a variavel de ambiente `PYARCHINIT_HOME` antes de iniciar o QGIS; quando definida, substitui a localizacao predefinida `~/pyarchinit_5`.

### Seccao Definicoes do Sitio

| Campo | Descricao |
|-------|-----------|
| **Site** | Nome do sitio predefinido para novos registos |
| **Experimental features** | Ativar funcionalidades experimentais (Sim/Nao) |

---

## Separador Instalacao da BD

Este separador permite instalar ou atualizar a base de dados do PyArchInit.

![Separador Instalacao da BD](images/01_configurazione/08_tab_installazione_db.png)
*Figura 8: Separador Instalacao da BD*

### Nova Instalacao

1. Selecionar **sqlite** ou **postgres** como tipo de base de dados
2. Clicar em **Connect**
3. Se a base de dados nao existir, clicar em **Install Database**
4. O sistema criara todas as tabelas necessarias

### Atualizacao da Base de Dados

Para instalacoes existentes:
1. Clicar em **Database Check/Update**
2. O sistema verifica a estrutura e aplica eventuais atualizacoes

> **Aviso**: Faca sempre uma copia de seguranca da sua base de dados antes de atualizar!

---

## Separador Ferramentas de Importacao

Ferramentas para importar dados de fontes externas.

### Importacao CSV

1. Selecionar o ficheiro CSV
2. Mapear as colunas para os campos da base de dados
3. Clicar em **Import**

### Importacao de Shapefile

Para importar dados GIS diretamente para as camadas do PyArchInit.

### Exportar um sitio para em.json (Extended Matrix)

A partir do menu **pyArchInit → Extended Matrix → Esporta sito in em.json…** um sitio inteiro passa para o formato de trabalho da Extended Matrix, o que o **EMStudio** abre nativamente.

O que esperar:

- o pyArchInit lista os sitios da base de dados: escolhe-se **um**;
- o ficheiro nasce em `pyarchinit_EM_folder` dentro da pasta de dados do plugin, com o nome do sitio (qualquer alfabeto: `Al-Khutm.em.json`, `Scavo_archeologico.em.json`);
- antes de o entregar, o pyArchInit **rele o ficheiro**: uma exportacao que nao rele igual nao e entregue;
- no fim pergunta se o quer **abrir logo no EMStudio**; se o EMStudio nao estiver instalado, o pyArchInit indica onde esta o ficheiro e **oferece-se para o instalar agora** (ver o paragrafo seguinte).

No ficheiro esta apenas o sitio escolhido, e cada unidade chega como aquilo que e:

- **so as linhas desse sitio**: numa base de dados com varios sitios, a documentacao e os periodos dos outros sitios ja nao entram na exportacao;
- **cada unidade com o tipo que declara**: as unidades virtuais continuam virtuais, os special finds e as continuidades continuam a ser o que sao, de modo que o EMStudio desenha o simbolo certo em vez de fazer de tudo uma camada;
- **os paradados viajam como paradados**, nao como unidades estratigraficas;
- uma **coluna vazia** da ficha ja nao se torna uma propriedade vazia no grafo.

O que o painel **«Vedi la matrice»** desenha e exatamente o que esta no ficheiro: olhar para ele e a maneira mais rapida de verificar a exportacao antes de a mandar para o EMStudio ou para uma sala.

> **Nota**: o GraphML sobrevive apenas como **importacao unica a partir do yEd**; o formato para ver e validar a matriz e o em.json.

### Instalar o EMStudio a partir do menu

O **EMStudio** e o visualizador da Extended Matrix: um programa a parte do projeto Extended Matrix (licenca GPL-3). O pyArchInit nao o contem — **descarrega-o e arranca-o**, quando lhe e pedido.

Com **pyArchInit → Extended Matrix → Installa EMStudio…** (Instalar EMStudio):

1. o pyArchInit le as releases oficiais do EMStudio e **escolhe o pacote para este computador** (macOS Apple Silicon, Windows, Linux);
2. antes de descarregar mostra uma janela com **versao, nome do ficheiro, tamanho, endereco de onde descarrega e pasta de destino** — `<pasta de dados do pyArchInit>/tools/EMStudio` — e espera um sim;
3. terminado o descarregamento **verifica a impressao sha256** declarada pela release: um ficheiro que nao corresponda nao e instalado;
4. no macOS **retirar a quarentena** faz parte da instalacao: a build nao esta assinada pela Apple e sem este passo o sistema diria que a aplicacao esta "danificada";
5. no fim indica onde foi instalado. Se o EMStudio ja estava la, pergunta se quer descarregar de novo a ultima versao.

Se a exportacao em em.json nao encontrar o EMStudio, **propoe instala-lo na hora** e depois abre o ficheiro.

> **Limite conhecido**: a release de hoje nao publica um pacote para os **Mac Intel**. Nesse caso o pyArchInit di-lo e indica a pagina das releases (github.com/ExtendedMatrix/EMStudio/releases), de onde se descarrega a mao.

### Ver a matriz dentro do QGIS

A partir do menu **pyArchInit → Extended Matrix → Vedi la matrice…** (Ver a matriz) a matriz de um sitio e desenhada num **painel acoplado a direita** da janela do QGIS. Nao e preciso EMStudio, nem um no StratiGraph, nem iniciar sessao, nem internet: o pyArchInit exporta o em.json do sitio para `pyarchinit_EM_folder` — o mesmo ficheiro da entrada **Esporta sito in em.json…** e do EMStudio — e desenha-o. Desde a versao 5.13.106-alpha a coluna da direita tem dois separadores, **Units** e **Narrative**: o segundo pede a uma IA que escreva a historia do sitio (ver o Tutorial 36, §10).

O que esperar:

- escolhe-se o **sitio** numa lista; o painel abre-se com a matriz ja ajustada a janela e, em cima, uma linha que diz **quantas unidades, quantas epocas e quantas relacoes** foram desenhadas;
- o desenho tem **uma faixa horizontal por cada periodo/fase**, a **mais recente em cima**, cada uma com o seu nome, os seus anos e a sua cor;
- cada unidade esta na faixa do periodo em que nasceu, e dentro da faixa e a estratigrafia que decide o nivel: **o que cobre e desenhado acima do que esta coberto**;
- cada unidade e desenhada com a **simbologia da Extended Matrix**, a das regras do s3dgraphy (ver a tabela);
- a **roda do rato** aproxima e afasta, um **duplo clique** devolve toda a matriz a janela (como o botao **Adatta** / Ajustar), um **clique sobre uma unidade** mostra a sua ficha no quadro da direita: definicao, interpretacao, periodo e fase, datacao, area, estrutura;
- sob a ficha aparecem os **media ligados a essa UE**: as miniaturas das fotos, com o seu nome. Se as imagens estiverem num armazenamento remoto as miniaturas nao se descarregam sozinhas — um botao **Carica le anteprime** (carregar miniaturas) pede-as, porque cada uma e um pedido de rede;
- o botao **Zoom sulla geometria** enquadra no mapa a planta da unidade. So fica ativo para as unidades que sao linhas da ficha UE (um no de continuidade ou um documento nao tem geometria), e procura entre as **camadas ja carregadas**, sem acrescentar nenhuma. Desde a 5.13.110-alpha, entre as camadas que sabem reconhecer a unidade ganha primeiro a **precisao dos campos** (o `id_us` da vista US, depois os campos `sito`/`area`/`us` da ficha, depois os dos desenhos `scavo_s`/`area_s`/`us_s`), a igualdade de campos a **geometria mais completa** (poligonos, depois linhas, depois pontos: assim a vista das cotas, que tem os mesmos campos da vista US, nao ganha mesmo que esteja no topo da legenda) e so se tudo o resto for igual a ordem da legenda. Se nenhuma camada carregada tiver os campos para reconhecer a unidade, ou se a planta nunca foi desenhada, o painel di-lo em vez de nao fazer nada.

| Unidade | Simbolo |
|---|---|
| UE — unidade estratigrafica | retangulo |
| USVs — unidade virtual estrutural | paralelogramo azul |
| USVn — unidade virtual nao estrutural | hexagono verde |
| SF — achado singular (special find) | octogono oliva |
| BR / CON — continuidade | losango preto |
| Extrator | pentagono |
| Combinador | hexagono tracejado |
| Documento | elipse |
| Propriedade | circulo tracejado |

**Salva SVG…** (Guardar SVG) e **Salva PNG…** (Guardar PNG) guardam o desenho onde se quiser. O **SVG e vetorial**: abre-se num navegador ou no Inkscape, amplia-se o quanto for preciso sem desfocar e imprime-se em qualquer tamanho, posteres incluidos.

A mesma matriz abre-se tambem a partir da janela **«Export Extended Matrix»** da ficha UE: o botao **«Vedi la matrice»**, ao lado de **«Apri in EMStudio»**, acende depois de uma exportacao em.json bem sucedida e desenha o ficheiro que acabou de sair.

> **Nota**: num sitio muito grande o painel di-lo por si, com um aviso na barra de mensagens do QGIS, e aconselha **guardar o SVG e ve-lo fora do QGIS**: percorrer no ecra um desenho de milhares de unidades e lento.

> **Nota**: a matriz e desenhada tambem quando a escavacao nao esta arrumada. As relacoes que apontam para um elemento de paradata ficam no desenho, e as unidades cujo nivel nao se consegue decidir porque as relacoes contem um ciclo sao desenhadas de qualquer modo: o painel nao recusa uma escavacao real.

### Entregar um sitio a uma sala StratiGraph

A partir de **pyArchInit → Extended Matrix → Consegna sito alla stanza…** as unidades de um sitio viajam para uma **sala** de um no StratiGraph (REST, uma entrega de cada vez — nao e preciso ficar ligado).

O que esperar:

- escolhe-se o **sitio**, depois a janela pede o **no** (ex. `http://127.0.0.1:8020`; para um no institucional `https://no.org/em` — escrever a raiz tambem funciona, `/em` e encontrado sozinho), a **sala** e, apenas se o no o exigir, um **token** (melhor na variavel de ambiente `STRATIGRAPH_TOKEN`: nunca e guardado);
- o resultado e uma frase: *«129 aplicadas em 129»* na primeira entrega; na segunda *«44 aplicadas em 129, 85 ja presentes»* — **as repeticoes nao duplicam nada**: os nos fundem-se, as arestas conhecidas voltam como «ja presentes»;
- as linhas que nao podem tornar-se unidades da sala (documentos, extratores, propriedades) sao listadas em *Mostrar detalhes*, nunca inventadas;
- **quem assina e quem entrega**: o autor e escrito pelo no a partir da identidade verificada, nao pelo payload.

Com **Extended Matrix → Apri il nodo (stanze)…** a sala abre-se **dentro do pyArchInit** (painel lateral): usa-se o Qt WebEngine se o perfil do QGIS o tiver, caso contrario o Qt WebKit, que o QGIS 3 ainda traz — assim o painel fica dentro do QGIS mesmo onde falta o WebEngine, e o navegador externo e so o ultimo recurso. Com uma sala configurada abre-se diretamente a sua pagina, sem ela abre-se a porta do no com todas as salas.

### Migrar toda a base de dados de uma so vez

Para transferir uma base de dados inteira para outra — de SQLite para PostgreSQL, de PostgreSQL para SQLite, ou entre duas do mesmo tipo — nao e preciso repetir a operacao tabela a tabela: escolha **ALL** na lista das tabelas e carregue em **Import**.

Sao copiadas **44 tabelas**: todas as fichas (incluindo orcamento, pessoal, presencas, equipamento, medicoes, inventario de pedras, arqueozoologia, determinacao de sexo e idade) **e todas as geometrias** (UE, UEM, cotas, sitios, acoes, documentacao, achados, individuos, amostras, sepulturas, estruturas, linhas de referencia, divisoes espaciais).

- **Antes de comecar**, se a base de destino ja tiver dados, o pyArchInit avisa e mostra quais tabelas e quantas linhas: onde nao ha restricao de unicidade os registos somam-se aos existentes. Pode cancelar.
- **Durante**, a barra de progresso indica a tabela em curso.
- **No fim**, uma unica janela resume quantas linhas passaram por tabela; *Mostrar detalhes* lista tambem o que nao passou, e porque.

O programa trata sozinho de: registar a coluna geometrica com o SRID dos dados quando a tabela de destino esta vazia (uma base SQLite criada do modelo recusaria todas as geometrias); converter em nulo os campos numericos vazios, que o PostgreSQL nao aceita; **manter os identificadores dos registos numa base de destino vazia**, para que as ligacoes (miniaturas, media, relacoes com as UE) continuem a funcionar.

> **Nota**: utilizadores, perfis, permissoes e registos de acesso **nao** sao migrados: pertencem a instalacao e contem as palavras-passe.

---

## Separador Graphviz

Configuracao do Graphviz para gerar diagramas Harris Matrix.

| Campo | Descricao |
|-------|-----------|
| **Graphviz Path** | Caminho para a instalacao do Graphviz (ex.: `/usr/bin/` no Linux) |
| **Check Graphviz** | Verificar a instalacao do Graphviz |

### Instalar o Graphviz

**Windows**: Descarregar a partir de [graphviz.org](https://graphviz.org/download/)

**macOS**: `brew install graphviz`

**Linux**: `sudo apt install graphviz`

---

## Separador PostgreSQL

Definicoes avancadas do servidor PostgreSQL.

| Campo | Descricao |
|-------|-----------|
| **pg_dump path** | Caminho para o pg_dump para copias de seguranca |
| **psql path** | Caminho para o comando psql |

---

## Separador Ajuda

Contem ligacoes e recursos uteis.

| Recurso | Descricao |
|---------|-----------|
| Video Tutorial | Ligacao para video tutoriais no YouTube |
| Documentacao Online | https://pyarchinit.github.io/pyarchinit_doc/index.html |
| Facebook | Pagina UnaQuantum |

---

## Separador FTP para Lizmap

Configuracao para publicacao web com Lizmap.

| Campo | Descricao |
|-------|-----------|
| **FTP Host** | Endereco do servidor FTP |
| **FTP User** | Nome de utilizador FTP |
| **FTP Password** | Palavra-passe FTP |
| **Remote Path** | Caminho de destino no servidor |

---

## Separador Rust Acceleration

O pyArchInit contém um módulo nativo escrito em Rust (`pyarchinit_core`) que acelera dois cálculos:

- **mapas de calor das UT**: a interpolação IDW é cerca de 35 vezes mais rápida;
- **exportação da matriz de Harris**: a redução transitiva é feita dentro do QGIS, sem executar o `tred` do Graphviz (10 000 UE em poucos centésimos de segundo).

O módulo já vem incluído no plugin para Windows, Linux (x86_64 e ARM) e macOS (Intel e Apple Silicon): não há nada a instalar. O separador mostra o estado (**Installed**, com o ficheiro em uso, ou **Not installed** com o motivo) e a plataforma. A caixa **Enable Rust acceleration** liga-o ou desliga-o, com efeito imediato.

Sem Rust, o plugin usa o código Python equivalente e dá os mesmos resultados, apenas mais devagar. A ordem estratigráfica fica sempre em Python: aí é mais rápida do que Rust.

---

## Workspace de Paradata (apenas PostgreSQL)

No **Separador DB Sync** da janela de configuracao encontra-se a seccao **Paradata Workspace**, que permite personalizar a pasta onde sao guardados os ficheiros `paradata_<sitio>.graphml` e `groups_<sitio>.graphml` quando se trabalha com uma base de dados PostgreSQL.

> **Apenas PostgreSQL**: os utilizadores de SQLite nao sao afetados por esta opcao. Com SQLite, os ficheiros de paradata continuam a ser guardados ao lado do ficheiro `.sqlite` (comportamento legado byte-identico).

### Caminho predefinido

Sem override, o caminho resolvido e:

```
~/pyarchinit_5/pyarchinit_DB_folder/<host>_<port>_<dbname>/<sitio>/
```

Exemplo: `~/pyarchinit_5/pyarchinit_DB_folder/localhost_5432_pyarchinit/Volterra/`

E a pasta de dados do pyArchInit 5; o campo vazio mostra-a como sugestao.

### Personalizar o caminho

- **Procurar...** abre um dialogo de ficheiros para escolher uma pasta. O caminho e guardado imediatamente nas QSettings do QGIS.
- Tambem se pode **escrever** o caminho diretamente no campo de texto: o valor e persistido ao sair do campo (sinal `editingFinished`). Deixar o campo vazio remove o override.
- **Repor** limpa o campo, remove a chave das QSettings e restaura o caminho predefinido, `~/pyarchinit_5/pyarchinit_DB_folder` (antes da 5.13.124-alpha voltava por engano para a pasta do pyArchInit 4, `~/pyarchinit`).

### Cadeia de resolucao (quem ganha)

Dentro do QGIS o caminho efetivo decide-se assim:

1. O **Paradata Workspace** desta seccao (QSettings `pyarchinit/paradata_workspace`), se estiver definido.
2. A **variavel de ambiente `PYARCHINIT_WORKSPACE_DIR`**, se ja estava definida antes de iniciar o QGIS (util para scripts CI/teste).
3. O valor **predefinido** `~/pyarchinit_5/pyarchinit_DB_folder/`, que segue a pasta de dados (`PYARCHINIT_HOME`, se estiver definida).

Fora do QGIS (scripts, testes, linha de comandos) so conta a variavel de ambiente, e os scripts do pyArchInit definem-na eles proprios na pasta de dados. Os valores vazios sao ignorados.

### Quando produz efeito

As alteracoes sao **imediatas**: o proximo acesso a ParadataStore / GroupStore (por exemplo, gravar paradata numa ficha US ou exportar uma Matrix) usa o novo caminho. **Nao e necessario reiniciar o QGIS.**

### Casos de uso

- **Unidade de rede partilhada**: apontar o workspace para um caminho de rede (ex. `/Volumes/team/pyarchinit_workspace`) para partilhar paradata entre utilizadores num PostgreSQL centralizado.
- **Backup separado**: manter os ficheiros de paradata fora da pasta pessoal para facilitar copias de seguranca dedicadas.
- **Testes isolados**: definir `PYARCHINIT_WORKSPACE_DIR` em scripts de teste para nao poluir o workspace predefinido.

---

## Resolucao de Problemas

### Falha na Ligacao

**Causas**:
- Credenciais incorretas
- Servidor nao esta em execucao
- Firewall a bloquear a ligacao

**Solucoes**:
- Verificar nome de utilizador e palavra-passe
- Verificar se o servico PostgreSQL esta a funcionar
- Verificar as regras da firewall

### Base de Dados Nao Encontrada

**Causa**: Base de dados ainda nao instalada

**Solucao**: Ir ao separador Instalacao da BD e clicar em Install Database

---

## Boas Praticas

1. **Fazer copias de seguranca regularmente**: Utilizar a funcao de Copia de Seguranca e Restauro
2. **Usar PostgreSQL para equipas**: Melhor suporte multiutilizador
3. **Definir caminhos corretos**: Assegurar que todas as definicoes de caminhos apontam para diretorios validos
4. **Testar a ligacao**: Verificar sempre a ligacao antes de comecar a trabalhar

---

*Ultima atualizacao: janeiro de 2026*

---

## Animacao Interativa

Explore a animacao interativa para compreender melhor o processo de instalacao e configuracao.

[Abrir Animacao de Instalacao](../../animations/pyarchinit_installation_animation.html)

Explore a animacao interativa para a gestao de armazenamento remoto.

[Abrir Animacao de Armazenamento Remoto](../../animations/pyarchinit_remote_storage_animation.html)

# PyArchInit - Gestao de Obra

## Indice
1. [Introdução](#introdução)
2. [Acesso ao módulo](#acesso-ao-módulo)
3. [Painel de Obra](#painel-de-obra)
4. [Pessoal](#pessoal)
5. [Presenças](#presenças)
6. [Equipamento](#equipamento)
7. [Orçamento](#orçamento)
8. [Medição e cálculo DEM](#medição-e-cálculo-dem)
9. [Visualização 2D e 3D da medição](#visualização-2d-e-3d-da-medição)
10. [Exportação PDF e CSV do painel](#exportação-pdf-e-csv-do-painel)
11. [Fluxo de trabalho recomendado](#fluxo-de-trabalho-recomendado)
12. [Resolução de problemas](#resolução-de-problemas)
13. [Perguntas frequentes](#perguntas-frequentes)

---

## Introdução

O módulo **Gestão de Obra** reúne as ferramentas para a parte operacional e administrativa de uma escavação: pessoal, presenças diárias, equipamento, orçamento e medição dos volumes escavados a partir de dois DEM. Os dados ficam na base de dados do PyArchInit (PostgreSQL ou SQLite) juntamente com os da escavação, e cada registo pertence a um **sítio**.

<!-- VIDEO: Introdução ao módulo Gestão de Obra -->
> **Vídeo tutorial**: [Inserir a ligação do vídeo de introdução à Gestão de Obra]

### Componentes do módulo

O módulo é composto por cinco janelas:

| Janela | Descrição | Tabela |
|--------|-----------|--------|
| **Painel de Obra** | Resumo de orçamento, pessoal e equipamento, medição, exportação PDF/CSV | `budget_table`, `presenze_table`, `attrezzature_table`, `computo_metrico_table` (leitura e histórico) |
| **Pessoal** | Dados pessoais e contratuais das pessoas da obra | `personale_table` |
| **Presenças** | Registo diário de presenças, férias, doenças e horas trabalhadas | `presenze_table` |
| **Equipamento** | Inventário do equipamento com estado, atribuição e manutenções | `attrezzature_table` |
| **Orçamento** | Rubricas de despesa por ano com montantes previstos e efetivos, mais um separador de análise | `budget_table` |

### Vocabulários (thesaurus)

As listas pendentes principais das fichas são preenchidas a partir do **Thesaurus** com os códigos **14.1–14.7**. Uma base de dados nova não tem entradas: as de exemplo, em 11 línguas, estão apenas na base de dados de exemplo `pyarchinit_db.sqlite`, e cada projeto usa-as, altera-as ou escreve as suas. A ficha mostra as da língua do QGIS e depois as que só existem noutra língua. As listas são editáveis: também se pode escrever um valor à mão.

| Código | Campo | Valores predefinidos (português) |
|--------|-------|----------------------------------|
| **14.1** | Pessoal › Função | Diretor, Responsável de área, Arqueólogo, Técnico, Operário, Restaurador, Topógrafo, Desenhador, Fotógrafo, Estudante |
| **14.2** | Pessoal › Tipo de Contrato | Efetivo, Termo certo, Colaboração, Independente, Voluntário, Estágio |
| **14.3** | Presenças › Tipo de Dia | Trabalho, Férias, Doença, Licença, Descanso, Deslocação |
| **14.4** | Equipamento › Categoria | Maquinaria, Instrumento topográfico, Equipamento fotográfico, Ferramenta manual, Equipamento de segurança, Equipamento de laboratório, Veículo |
| **14.5** | Equipamento › Estado | Em uso, Em manutenção, Fora de serviço, Disponível |
| **14.6** | Equipamento › Propriedade | Próprio, Aluguer, Comodato, Empréstimo |
| **14.7** | Orçamento › Categoria | Pessoal, Materiais, Equipamentos, Logística, Documentação, Laboratório, Outro |

---

## Acesso ao módulo

### A partir da barra de ferramentas

O módulo tem uma barra de ferramentas própria, **«pyArchInit - Gestione Cantiere»**, com cinco ícones (separados em três grupos). Os ícones têm o nome em português:

1. **«Painel de Obra»** -- abre o painel de resumo
2. **«Pessoal»** -- abre a ficha do pessoal
3. **«Presenças»** -- abre a ficha das presenças
4. **«Equipamento»** -- abre a ficha do equipamento
5. **«Orçamento»** -- abre a ficha do orçamento

<!-- IMAGE: Barra de ferramentas Gestão de Obra com os 5 ícones -->
> **Fig. 1**: Os cinco ícones da barra «pyArchInit - Gestione Cantiere»

### A partir do menu

As mesmas cinco entradas encontram-se no menu de módulos do QGIS (**Plugins**) › **pyArchInit - Archaeological GIS Tools**.

### Permissões

Com uma base de dados **SQLite** o acesso é sempre livre. Com **PostgreSQL**, se existir a tabela de utilizadores do pyArchInit (`pyarchinit_users`), as cinco janelas só abrem para os utilizadores ativos com função **admin** ou **responsabile** e para o superutilizador `postgres`; aos restantes aparece a mensagem **«Acesso Negado»**. Um utilizador que não conste da tabela, ou uma base de dados sem a tabela, tem acesso livre.

---

## Painel de Obra

O **Painel de Obra** (controlador: `Cantiere.py`) é o painel de controlo do módulo. Não se preenche: lê os dados das outras fichas.

### Cabeçalho: Sítio, Ano, Atualizar

Em cima, sempre visíveis, encontram-se:

| Controlo | Funcionamento |
|----------|---------------|
| **Sítio** | Lista dos sítios da ficha Sítio. Se na configuração estiver definido um sítio de trabalho, é selecionado ao abrir |
| **Ano** | O ano corrente e os nove anteriores. Vale **apenas para o orçamento**: pessoal, equipamento e histórico de medições não dependem do ano |
| **Atualizar** | Volta a ler os dados da base de dados |

Ao mudar de sítio ou de ano o painel atualiza-se sozinho.

### Os três separadores

| Separador | Conteúdo |
|-----------|----------|
| **Resumo** | Em cima o **Resumo Orçamento**; por baixo, lado a lado, os resumos **Pessoal** e **Equipamento** |
| **Medição** | Escolha dos DEM e dos polígonos, **Calcular**, área e volume, **Guardar**, o quadro **Análise de custos**, os botões **Ver 2D**, **Ver 3D**, **Exportar 2DM + 3D** e a tabela do histórico de medições |
| **Exportação** | Os botões **Exportar PDF** e **Exportar CSV** |

<!-- IMAGE: Separadores Resumo / Medição / Exportação do Painel de Obra -->
> **Fig. 2**: O Painel de Obra com o cabeçalho Sítio / Ano / Atualizar e os três separadores

### Resumo Orçamento

Considera as rubricas de orçamento do sítio e do ano selecionados:

- **Previsto**: soma dos montantes previstos
- **Gasto**: soma dos montantes efetivos
- **Barra de progresso**: percentagem do gasto sobre o previsto (para nos 100%; a zero se não houver previsto)
- **Gráfico circular «Orçamento por Categoria»**: montantes **efetivos** agrupados por categoria (Plotly se estiver disponível, caso contrário matplotlib). As rubricas sem categoria vão para «Other». Se nenhuma rubrica tiver montante efetivo, o gráfico não é desenhado

<!-- IMAGE: Resumo do orçamento com barra de progresso e gráfico circular -->
> **Fig. 3**: Resumo do orçamento com barra de progresso e gráfico por categoria

### Resumo Pessoal

Lê a ficha Presenças do sítio:

| Indicador | Como é calculado |
|-----------|------------------|
| **Presentes** | Linhas com um tipo de dia trabalhado: «Trabalho» ou «Deslocação» (e os seus equivalentes nas outras línguas, além dos valores de versões anteriores como «Ordinaria», «Mezza giornata», «Formazione») |
| **Férias** | Linhas com tipo de dia «Férias» |
| **Baixa** | Linhas com tipo de dia «Doença» |
| **Horas Totais** | Soma das horas normais e extra do mês corrente |
| **Custo Total** | Soma dos custos diários do mês corrente |

A comparação não distingue maiúsculas de minúsculas. «Licença» e «Descanso» não entram em nenhum contador. Atenção a dois recursos alternativos:

- **Presentes / Férias / Baixa** contam as presenças **de hoje**; se hoje não houver nenhum registo, contam **todos** os registos do sítio.
- **Horas Totais / Custo Total** somam o **mês corrente**; se no mês não houver nada, somam **todos** os registos do sítio.

<!-- IMAGE: Resumo do pessoal no painel -->
> **Fig. 4**: Resumo do pessoal no Painel de Obra

### Resumo Equipamento

| Indicador | Como é calculado |
|-----------|------------------|
| **Total** | Todo o equipamento do sítio |
| **Em Uso** | Estado «Em uso» (e os equivalentes nas outras línguas) |
| **Em Manutenção** | Estado «Em manutenção» |
| **Aviso de manutenção** | A vermelho **«⚠ N manutenções em atraso!»** se houver equipamento com **Próxima Manutenção** anterior a hoje; caso contrário a verde **«Sem atrasos»** |

O equipamento **abatido** («Fora de serviço», e os valores antigos «Dismessa», «Fuori uso») não gera o aviso. Os estados «Fora de serviço» e «Disponível» não têm contador próprio: entram apenas em **Total**.

<!-- IMAGE: Resumo do equipamento com aviso de manutenção vencida -->
> **Fig. 5**: Resumo do equipamento com o aviso das manutenções vencidas

### Histórico de medições

No fundo do separador **Medição** uma tabela lista as medições **guardadas** para o sítio, com as colunas **Data**, **Tipo**, **Área (m²)**, **Volume (m³)** e **Notas**. O cálculo e o armazenamento são descritos na secção [Medição e cálculo DEM](#medição-e-cálculo-dem).

---

## Pessoal

A ficha **Pessoal** (controlador: `Personale.py`) é o registo das pessoas da obra. Tem a barra de ferramentas DBMS padrão do PyArchInit (navegação, novo registo, guardar, eliminar, pesquisar, ordenar, mostrar todos).

### Campos da ficha

| Secção | Campo | Descrição |
|--------|-------|-----------|
| Cabeçalho | **Sítio** | Sítio da obra. **Obrigatório** |
| Dados Pessoais | **Nome**, **Apelido** | **Obrigatórios** |
| Dados Pessoais | **Função** | Lista do thesaurus 14.1 |
| Dados Pessoais | **Qualificação** | Título profissional, texto livre |
| Dados Pessoais | **NIF** | Com o sítio forma a chave única: não pode haver duas pessoas com o mesmo NIF no mesmo sítio |
| Dados Pessoais | **Email**, **Telefone**, **Morada** | Contactos |
| Dados Pessoais | **Data de Nascimento** | Calendário |
| Contrato | **Tipo de Contrato** | Lista do thesaurus 14.2 |
| Contrato | **Data de Início**, **Data de Fim** | Período do contrato |
| Contrato | **Taxa Horária** | Euros por hora; a ficha Presenças calcula com ela o custo do dia |
| Contrato | **Taxa Diária** | Euros por dia; a ficha Presenças usa-a (÷ 8 horas) quando não há taxa horária; aparece na lista do pessoal das exportações do Painel |
| Contrato | **IBAN** | Dado administrativo |
| Estado | **Ativo** | Caixa: assinalada = em serviço. É apenas uma informação, não filtra as outras fichas |
| Em baixo | **Notas** | Texto livre |

As datas que não se definem ficam a **01/01/2000** e são guardadas assim. Os montantes escrevem-se com ponto decimal; um valor não numérico é descartado.

<!-- IMAGE: Ficha Pessoal com os campos preenchidos -->
> **Fig. 6**: A ficha Pessoal

---

## Presenças

A ficha **Presenças** (controlador: `Presenze.py`) é o registo diário. Cada linha é única por **sítio, pessoa, data e turno**: dois turnos diferentes da mesma pessoa no mesmo dia são permitidos.

### Campos da ficha

| Campo | Descrição |
|-------|-----------|
| **Sítio** | **Obrigatório** |
| **Pessoal** | Lista com as pessoas do sítio na forma «id - Nome Apelido»; na base de dados guarda-se o número `id_personale` |
| **Data** | **Obrigatória**: com a data predefinida 01/01/2000 a gravação é bloqueada |
| **Hora de Entrada**, **Hora de Saída** | Formato hh:mm; com as duas preenchidas, a ficha calcula as horas |
| **Horas Normais**, **Horas Extra** | Calculadas a partir das horas: até 8 horas normais, o resto é extra. As horas extra podem corrigir-se à mão (ponto decimal) |
| **Tipo de Dia** | Lista do thesaurus 14.3 |
| **Turno** | Texto livre (p. ex. «Manhã», «Tarde») |
| **Área de Trabalho** | Texto livre |
| **Custo Diário** | Euros, calculado a partir da taxa da pessoa (ver abaixo) |
| **Notas** | Texto livre |

Como a ficha calcula as horas e o custo:

- As **horas** recalculam-se quando se **altera** a Hora de Entrada ou a Hora de Saída e se sai do campo (Enter ou Tab). Uma saída anterior à entrada conta como turno que passa a meia-noite. A ficha não tem campo para a pausa: conta o intervalo inteiro, por isso a pausa tira-se corrigindo a hora
- O **custo** é (horas normais + horas extra × 1,25) × **Taxa Horária** da pessoa (ficha Pessoal); se a pessoa só tem **Taxa Diária**, a taxa horária é a diária ÷ 8. Recalcula-se quando mudam as horas, quando se corrigem as horas extra e quando se escolhe a pessoa
- Se a pessoa não tem nenhuma taxa, o custo fica como está
- Percorrer os registos **não** recalcula nada: as horas e o custo guardados, também com versões anteriores, ficam até se alterar uma hora, as horas extra ou a pessoa

### Botões rápidos

| Botão | Efeito |
|-------|--------|
| **Registar Hoje** | Data de hoje, **Tipo de Dia = «Trabalho»**, hora de entrada = hora atual, 8 horas normais, 0 de extra, **Turno = «Manhã»**; se a pessoa já estiver escolhida, o custo a partir da sua taxa |
| **Férias** / **Baixa Médica** / **Licença** | Data de hoje, o tipo de dia correspondente («Férias», «Doença», «Licença»), horários limpos, horas e custo a 0 |

O tipo de dia é obtido do thesaurus na língua em uso («Working», «Arbeitstag»… em inglês, alemão…); se o thesaurus estiver vazio usa-se o mesmo valor predefinido. Se se estava a consultar um registo, o botão passa primeiro a um **novo registo** e só depois o preenche, por isso o registo consultado não muda; os quatro botões comportam-se da mesma forma partindo de um registo novo ou de um consultado. O registo deve depois ser guardado com **Guardar**.

### Exportação

- **Exportar PDF**: relatório A4 horizontal dos registos atuais (os mostrados após uma pesquisa, ou todos), com nome e apelido em vez do número da pessoa
- **Exportar Excel**: ficheiro **CSV** ou **Excel (.xlsx)** dos registos atuais; a pessoa sai como número `id_personale`

<!-- IMAGE: Ficha Presenças com os botões rápidos -->
> **Fig. 7**: A ficha Presenças com os botões Registar Hoje, Férias, Baixa Médica, Licença

---

## Equipamento

A ficha **Equipamento** (controlador: `Attrezzature.py`) é o inventário da obra. Cada equipamento é único por **sítio e código de inventário**.

### Campos da ficha

| Secção | Campo | Descrição |
|--------|-------|-----------|
| Cabeçalho | **Sítio** | **Obrigatório** |
| Identificação | **Código de Inventário** | Com o sítio forma a chave única |
| Identificação | **Nome** | **Obrigatório**, escreve-se à mão |
| Identificação | **Categoria** | Lista do thesaurus 14.4 |
| Identificação | **Marca**, **Modelo**, **Número de Série** | Texto livre |
| Propriedade e Custos | **Propriedade** | Lista do thesaurus 14.6 |
| Propriedade e Custos | **Data de Compra**, **Custo de Compra**, **Custo Aluguer/Dia** | Datas e montantes em euros |
| Estado e Atribuição | **Estado** | Lista do thesaurus 14.5 |
| Estado e Atribuição | **Atribuído a** | Número identificador da pessoa (id da ficha Pessoal); aceita apenas números, vazio se não estiver atribuído |
| Manutenção | **Última Manutenção**, **Próxima Manutenção** | Calendário |
| Em baixo | **Notas** | Texto livre |

### Valores do estado

| Valor | Efeito no Painel |
|-------|------------------|
| **Em uso** | Contado em «Em Uso» |
| **Em manutenção** | Contado em «Em Manutenção» |
| **Fora de serviço** | Considerado abatido: nenhum aviso de manutenção |
| **Disponível** | Apenas no total |

### Aviso de manutenção

Ao abrir um registo, se a **Próxima Manutenção** for **hoje ou já tiver passado**, a ficha mostra um aviso «O equipamento '…' precisa de manutenção!», exceto para o equipamento fora de serviço. O Painel, pelo contrário, conta as datas **anteriores a hoje**.

Atenção: uma **Próxima Manutenção** nunca definida fica a 01/01/2000 e por isso aparece como vencida. Depois de cada intervenção atualize tanto a última como a próxima manutenção.

<!-- IMAGE: Ficha Equipamento com os campos preenchidos -->
> **Fig. 8**: A ficha Equipamento

---

## Orçamento

A ficha **Orçamento** (controlador: `Budget.py`) tem dois separadores: **Dados** e **Análise**.

### Separador Dados

| Secção | Campo | Descrição |
|--------|-------|-----------|
| Cabeçalho | **Sítio** | **Obrigatório** |
| Cabeçalho | **Ano** | **Obrigatório** e numérico |
| Rubrica de Despesa | **Categoria** | Lista do thesaurus 14.7; totais e gráficos agrupam por este valor |
| Rubrica de Despesa | **Descrição** | Texto livre |
| Rubrica de Despesa | **Fornecedor**, **Número da Fatura** | Texto livre |
| Rubrica de Despesa | **Data da Despesa** | Usada pelo gráfico mensal da Análise |
| Rubrica de Despesa | **Data de Registo** | Referência administrativa |
| Montantes | **Montante Previsto**, **Montante Efetivo** | Euros, com ponto decimal |
| Em baixo | **Notas** | Texto livre |

Várias rubricas podem ter a mesma categoria.

### Separador Análise

Atualiza-se quando é aberto ou com **Atualizar Análise**; o filtro **Ano** (vazio = todos os anos) restringe as rubricas do sítio.

- Quatro quadros: **Total Previsto**, **Total Efetivo**, **Desvio** (previsto − efetivo: verde se positivo, vermelho se negativo) e **Utilização do Orçamento** (barra verde até 100%, vermelha acima)
- Tabela por categoria: previsto, efetivo, desvio, percentagem e estado **Abaixo do Orçamento** / **No Orçamento** / **Acima do Orçamento**, com linha de totais
- Gráficos **Despesa por Categoria**, **Tendência Mensal de Despesas** (por mês da Data da Despesa) e **Desvio por Categoria**
- **Exportar PDF Análise**: PDF do resumo

### Exemplo de estrutura do orçamento

| Categoria | Descrição | Montante previsto | Montante efetivo |
|-----------|-----------|:-----------------:|:----------------:|
| Pessoal | Honorários arqueólogos | 15000.00 | 12350.00 |
| Pessoal | Honorários operários | 8000.00 | 7200.00 |
| Equipamentos | Aluguer estação total | 3000.00 | 3000.00 |
| Materiais | Lonas de cobertura | 500.00 | 480.00 |
| Logística | Combustível | 2000.00 | 1800.00 |
| Documentação | Sacos, etiquetas, fichas | 300.00 | 250.00 |

<!-- IMAGE: Separador Análise da ficha Orçamento -->
> **Fig. 9**: O separador Análise da ficha Orçamento

---

## Medição e cálculo DEM

A medição faz-se no separador **Medição** do Painel e compara **dois DEM** da mesma escavação: um **antes** e um **depois**.

### Os controlos

| Controlo | Uso |
|----------|-----|
| **DEM anterior** | Raster do terreno antes da escavação |
| **DEM posterior** | Raster do terreno depois da escavação |
| **Camada de polígonos** | Opcional: polígono da área de intervenção, usado como **máscara de recorte** |
| **Muros / Estruturas** | Opcional: polígonos de muros e estruturas a **excluir** do volume |
| **Calcular** | Executa o cálculo |
| **Área (m²)**, **Volume (m³)** | Resultados |
| **Guardar** | Guarda o resultado no histórico |

As listas mostram as camadas raster e poligonais do projeto QGIS e **são recarregadas a cada clique em Calcular**: uma camada adicionada depois de abrir o painel encontra-se de imediato.

### Procedimento

1. Carregar no QGIS os dois DEM (mesmo sistema de referência)
2. Abrir o **Painel de Obra**, separador **Medição**
3. Escolher **DEM anterior** e **DEM posterior**: devem ser dois rasters **diferentes** (também como ficheiros no disco), caso contrário o cálculo para com um aviso
4. Opcional: escolher a **Camada de polígonos** e/ou **Muros / Estruturas**
5. Premir **Calcular**
6. Ler a área e o volume; premir **Guardar** para os conservar no histórico

### O que calcula

- A diferença é **DEM pre − DEM post** sobre a grelha do DEM pre: valores **positivos** = terreno retirado (escavação), **negativos** = terreno acrescentado (aterro)
- **Volume (m³)**: soma dos valores absolutos da diferença pela área do píxel, ou seja, o movimento de terras total (escavação + aterro)
- **Área (m²)**: superfície das células em que a diferença ultrapassa **1 cm**

### Polígono de recorte

Com uma **Camada de polígonos** escolhida, ambos os DEM são recortados pelo polígono **antes** da diferença, sobre a mesma grelha de píxeis do DEM pre (assim os dois recortes ficam alinhados). Os DEM recortados são adicionados ao projeto. O resultado do recorte (ficheiros escritos, ou o motivo da falha: CRS diferente, nenhuma interseção, ficheiro ilegível) aparece na **barra de mensagens do QGIS**.

### Muros e estruturas

Com uma camada em **Muros / Estruturas**, as células cobertas pelos polígonos dos muros passam a NODATA no raster de diferença e não entram no volume. A barra de mensagens confirma-o (p. ex. `walls masked: muri_trincea_42`).

### Armazenamento no histórico

O cálculo **não** se guarda sozinho: fá-lo **Guardar**, que regista sítio, nome «Calcolo aaaa-mm-dd hh:mm», tipo `differenza_dem`, nomes dos DEM e do polígono, área, volume e data. O histórico atualiza-se de imediato. As medições do tipo `dem_poligono` guardadas com versões anteriores continuam visíveis no histórico, mas esta modalidade já não pode ser escolhida: o polígono serve apenas de recorte.

### Análise de custos

O quadro **Análise de custos**, por baixo de **Guardar**, tem dois valores a definir:

- **Custo unitário** (€/m³)
- **Produtividade** (m³ por dia)

e três resultados calculados sobre o volume atual: **Custo total** (volume × custo unitário), **Dias estimados** (volume ÷ produtividade) e **Custo diário** (custo unitário × produtividade). Os dois valores são memorizados **por sítio** nas definições do QGIS (`pyArchInit/site_dashboard/costs/<sítio>/…`) e recarregados quando se volta a esse sítio.

### Aplicações práticas

- **Volumes de escavação**: comparando os DEM de duas campanhas obtém-se o volume movimentado
- **Setores**: com o polígono de recorte o cálculo limita-se a uma sondagem ou a uma área
- **Estruturas**: com os muros excluídos, o volume é apenas o da terra
- **Documentação progressiva**: o histórico regista o avanço ao longo do tempo

<!-- IMAGE: Separador Medição depois de um cálculo -->
> **Fig. 10**: O separador Medição depois de um cálculo, com área, volume e Análise de custos

---

## Visualização 2D e 3D da medição

### O que acontece quando prime «Calcular»

1. O raster de diferença é guardado como GeoTIFF em `<PYARCHINIT_HOME>/site_dashboard/<nome do sítio>/`, onde ficam também os recortes, o polígono da área e os ficheiros 2DM
2. É adicionado ao projeto no grupo **«Painel de Obra - Medição»**
3. Recebe uma rampa de cores divergente centrada no zero: **vermelho** para a escavação (valores positivos), **azul** para o aterro (valores negativos), quase branco em torno do zero
4. As células com variação superior a 1 cm tornam-se uma camada poligonal **«Cut area - <sítio>»** (GeoPackage), com preenchimento vermelho semitransparente, no mesmo grupo
5. O mapa enquadra-se na extensão do cálculo
6. Ficam ativos os botões **Ver 2D**, **Ver 3D** e **Exportar 2DM + 3D**

### Ver 2D

Abre a janela **«Secções DEM - Medição»** (matplotlib):

| Painel | Descrição |
|--------|-----------|
| **Diferença DEM (anterior - posterior)** | Mapa de calor da diferença |
| **Distribuição escavação / aterro** | Histograma das profundidades de escavação e das alturas de aterro |
| **Secção longitudinal (E-O)** | DEM pre e DEM post ao longo de uma linha, com o volume escavado preenchido entre as duas linhas |
| **Secção transversal (N-S)** | O mesmo ao longo de uma coluna |
| **Linha (0 = norte)** / **Coluna (0 = oeste)** | Deslocam as duas secções sobre o raster |
| **Guardar PNG** | Guarda a figura inteira como imagem |

Se a janela não puder ser aberta, o botão limita-se a enquadrar o mapa no raster de diferença.

<!-- IMAGE: Janela DEM Sections com mapa de calor, histograma e secções -->
> **Fig. 11**: A janela de Ver 2D com mapa de calor, histograma e as duas secções

### Ver 3D

Abre a **«Vista 3D DEM - Medição»** escolhendo o primeiro motor disponível, pela ordem:

1. **PyVista** (VTK)
2. **Plotly** numa vista web (é necessário o Qt WebEngine)
3. **Vista 3D do QGIS** (`Qgs3DMapCanvas`), com o DEM pre como terreno e a diferença sobreposta
4. **matplotlib**, que funciona sempre (nos bordos do recorte podem aparecer picos)

O motor usado, ou o motivo pelo qual um foi ignorado, aparece na barra de mensagens do QGIS. Nas janelas PyVista, Plotly e matplotlib existem:

| Controlo | Descrição |
|----------|-----------|
| **Modo** | **Anterior + Posterior**, **Só diferença**, **Só DEM anterior** |
| **Exagero Z** | De 0,1 a 20 (predefinido 2) |
| **Guardar PNG** / **Fechar** | Guarda a imagem / fecha |

<!-- IMAGE: Vista 3D no modo Pre + Post -->
> **Fig. 12**: A vista 3D da medição no modo Pre + Post

### Exportar 2DM + 3D

Escreve no disco, na pasta do sítio, um ficheiro **2DM** para o DEM pre e outro para o DEM post (malha regular de quadriláteros; acima de cerca de **15 000 células** o DEM é reamostrado, as células NODATA são ignoradas e a malha segue o recorte). Depois abre a vista 3D (PyVista, caso contrário Plotly, caso contrário matplotlib). Os ficheiros 2DM **não** são carregados no projeto QGIS: destinam-se a programas externos.

---

## Exportação PDF e CSV do painel

Os botões estão no separador **Exportação**. É necessário um sítio selecionado. O ficheiro proposto é `site_dashboard_<sítio>_<ano>` na pasta do PyArchInit.

### Exportação PDF

Relatório A4 com:

- **Capa** com sítio, ano e data de geração
- **Resumo Orçamento** do sítio e do ano: tabela Categoria / Descrição / Previsto / Real / Diferença com total e gráfico de barras por categoria
- **Pessoal**: lista das pessoas do sítio (Nome, Apelido, Função, Contrato, Email, Tarifa Diária)
- **Inventário de Equipamento**: Código, Nome, Categoria, Marca, Modelo, Estado
- **Medição**: todas as medições guardadas do sítio, com área e volume totais
- **Análise de custos**: custo unitário e produtividade definidos e, para cada medição, volume, custo, dias e custo diário, com os totais
- **Estatísticas**: total de pessoal, total de equipamento, previsto, real, variação, número de medições, área e volume totais, escavação e aterro, custo total e dias

Nas estatísticas **Corte** soma os volumes das medições `differenza_dem` e **Aterro** os dos outros tipos (os antigos `dem_poligono`). O PDF usa caracteres Unicode, pelo que apresenta corretamente as letras acentuadas, o grego, o árabe, o romeno e o polaco.

### Exportação CSV

- Codificação **UTF-8 com BOM** e separador **`;`**, para que o Excel o abra corretamente
- Secções (na língua do QGIS): `=== METADADOS ===`, `=== ORÇAMENTO ===`, `=== PESSOAL ===`, `=== EQUIPAMENTO ===`, `=== MEDIÇÃO ===`, `=== ANÁLISE DE CUSTOS ===`, `=== RESUMO ===`
- O orçamento inclui fornecedor, fatura e data; o pessoal também o telefone; o equipamento também a propriedade
- Os cabeçalhos estão na língua do QGIS (todas as 11 línguas, incluindo o português)

<!-- IMAGE: PDF exportado do Painel -->
> **Fig. 13**: Exemplo de PDF exportado do Painel de Obra

---

## Fluxo de trabalho recomendado

### Fase inicial (antes da escavação)

1. **Configurar o sítio** na ficha Sítio do PyArchInit (se ainda não existir)
2. **Inserir o pessoal** com função, contrato e tarifas
3. **Inserir o equipamento** com estado e datas de manutenção
4. **Definir o orçamento**: as rubricas previstas para a campanha, com o ano e o montante previsto

### Fase operacional (durante a escavação)

1. **Registar as presenças todos os dias** (Registar Hoje, depois Guardar)
2. **Atualizar os montantes efetivos** do orçamento à medida que se gasta
3. **Atualizar o estado do equipamento** e as manutenções feitas
4. **Consultar o Painel** para acompanhar a evolução

### Fase de encerramento (fim da escavação)

1. **Calcular os volumes** com a medição e guardá-los com **Guardar**
2. **Verificar o orçamento final** no separador Análise
3. **Encerrar os contratos**: Data de Fim e caixa Ativo na ficha Pessoal
4. **Exportar** o PDF ou o CSV do Painel

```
Início campanha         Durante a escavação        Fim campanha
 +-----------+          +----------------+         +-----------+
 | Pessoal   |   --->   | Presenças      |   --->  | Medição   |
 | Equipam.  |          | (diárias)      |         |           |
 | Orçamento |          | Orçamento      |         | Orçamento |
 | (previsto)|          | (efetivo)      |         | (final)   |
 +-----------+          +----------------+         +-----------+
                              |
                        Painel de Obra
                        (monitorização contínua)
```

---

## Resolução de problemas

### O painel não mostra dados

- Verificar o **sítio** selecionado e premir **Atualizar**
- Para o orçamento verificar também o **ano**: o resumo considera apenas as rubricas desse ano
- Em PostgreSQL, se aparecer «Acesso Negado», é necessária a função admin ou responsabile

### «Presentes» fica a zero

- O tipo de dia deve ser «Trabalho» ou «Deslocação» (ou um equivalente nas outras línguas); um valor diferente escrito à mão não é contado
- «Licença» e «Descanso» não são contados como presenças

### O gráfico circular do orçamento está vazio

- O gráfico usa os **montantes efetivos**: é necessária pelo menos uma rubrica do sítio e do ano com montante efetivo superior a zero

### Avisos de manutenção inesperados

- Uma **Próxima Manutenção** nunca definida fica a 01/01/2000 e aparece como vencida: definir a data real
- Para um equipamento que já não é usado, definir o estado **Fora de serviço**

### O cálculo DEM para

- «Select both DEM layers»: escolher ambos os DEM
- O DEM pre e o DEM post são a mesma camada ou o mesmo ficheiro: escolher dois rasters diferentes
- O recorte não é aplicado: ler o motivo na barra de mensagens do QGIS (CRS diferente do dos DEM, polígono que não toca os rasters)

### A pessoa não aparece na lista Pessoal das Presenças

- A lista mostra apenas as pessoas do **sítio** selecionado na ficha Presenças

---

## Perguntas frequentes

### O módulo funciona tanto com PostgreSQL como com SQLite?

**Sim.** As tabelas e os valores do thesaurus são criados pela atualização da base de dados em ambos. Em PostgreSQL o acesso pode ser limitado por função (ver [Acesso ao módulo](#acesso-ao-módulo)).

### Posso gerir várias obras?

**Sim.** Cada registo pertence a um sítio; o Painel mostra o sítio selecionado.

### O orçamento está ligado aos custos do pessoal?

Não. O orçamento vem da ficha Orçamento, o custo do pessoal da soma dos custos diários das Presenças. Para os comparar convém uma rubrica de orçamento da categoria «Pessoal».

### As categorias de orçamento podem ser personalizadas?

**Sim.** Podem acrescentar-se valores ao thesaurus 14.7 ou escrever uma categoria à mão. Usar sempre os mesmos termos torna legíveis os totais e os gráficos.

### Os cálculos da medição perdem-se ao fechar o QGIS?

As medições guardadas com **Guardar** ficam na base de dados; os rasters e os polígonos ficam na pasta `site_dashboard` do sítio. Um cálculo não guardado não aparece no histórico.

### Posso eliminar uma medição do histórico?

Não a partir do Painel. As medições são linhas da tabela `computo_metrico_table` e podem ser eliminadas com uma consulta SQL.

---

*Documentação PyArchInit - Gestão de Obra*
*Versão: 5.31*
*Última atualização: Dezembro 2026*

# Tutorial 23: Pesquisa de Imagens

## Introducao

A funcao de **Pesquisa de Imagens** permite pesquisar rapidamente imagens na base de dados do PyArchInit, filtrando por sitio, tipo de entidade e outros criterios. E uma ferramenta complementar ao Gestor de Media para pesquisa global.

## Acesso

### Pelo Menu
**PyArchInit** > **Pesquisa de Imagens**

## Interface

### Painel de Pesquisa

```
+---------------------------------------------------------------+
| Pesquisa de imagens                                           |
+---------------------------------------------------------------+
| Filtros de pesquisa                                           |
|   Pesquisar texto: [..................]                       |
|   Tipo de entidade: [-- Todos -- | UE | Cerâmica | ... | UT]  |
|   [ ] Apenas sem etiqueta   [x] Pesquisa parcial              |
|   Sítio: [....]  Área: [....]                                 |
|   UE: [....]  N.º de inventário: [....]                       |
|   [Pesquisar]  [Limpar filtros]                               |
+---------------------------------------------------------------+
| Resultados: 3 imagens encontradas                             |
|  +------+  +------+  +------+                                 |
|  | img  |  | img  |  | img  |                                 |
|  +------+  +------+  +------+                                 |
+---------------------------------------------------------------+
| Detalhes da imagem selecionada                                |
|   Nome do ficheiro: ...                                       |
|   Entidade associada: ...                                     |
|   Sítio: ...                                                  |
|   Área/UE: ...                                                |
|   [Ir para a ficha] [Abrir imagem]                            |
|   [Abrir no Media Manager] [Exportar imagem]                  |
+---------------------------------------------------------------+
```

A janela usa a língua do QGIS: etiquetas, tipos de entidade e mensagens seguem a língua definida.

### Filtros Disponiveis

| Filtro | Descricao |
|--------|-----------|
| Pesquisar texto | Parte do nome do ficheiro (com "Apenas sem etiqueta" também a descrição) |
| Tipo de entidade | Tipo de ficha a que a imagem está associada |
| Apenas sem etiqueta | Apenas imagens não associadas a nenhum registo |
| Pesquisa parcial | Correspondência parcial para sítio, área, UE e número de inventário |
| Sítio | Sítio (para UT: o projeto) |
| Área | Área |
| UE | Número da UE |
| N.º de inventário | Número de inventário (apenas para Materiais) |

### Tipos de Entidade

| Tipo | Descricao |
|------|-----------|
| -- Todos -- | Todas as entidades |
| UE | Unidades estratigráficas |
| Cerâmica | Ficha de Cerâmica (Pottery) |
| Materiais | Inventário de materiais |
| Sepultura | Sepulturas |
| Estrutura | Estruturas |
| UT | Unidades topográficas: o filtro "Sítio" pesquisa no projeto da UT |

## Funcionalidades

### Pesquisa Basica

1. Selecionar os filtros pretendidos
2. Clicar em **"Pesquisar"**
3. Ver os resultados na grelha

### Acoes sobre os Resultados

| Botao | Funcao |
|-------|--------|
| Ir para a ficha | Abre a ficha do registo associado (com "-- Todos --" escolher primeiro um tipo) |
| Abrir imagem | Abre a imagem (cópia redimensionada ou, se faltar, o original) |
| Abrir no Media Manager | Abre o Media Manager |
| Exportar imagem | Guarda uma cópia da imagem |

### Menu de Contexto (Clique direito)

- **Abrir imagem**
- **Exportar imagem...**
- **Ir para a ficha**

### Pesquisa de Imagens Sem Etiqueta

Caixa de seleção **"Apenas sem etiqueta"**:
- Encontra imagens na base de dados sem associacoes
- Util para limpeza e organizacao
- Permite identificar imagens a catalogar

## Fluxo de Trabalho Tipico

### 1. Encontrar Imagens de um Sitio

```
1. Selecionar sitio no ComboBox
2. Deixar "-- Todos --" para tipo de entidade
3. Clicar em Pesquisar
4. Navegar pelos resultados
```

### 2. Encontrar Imagens de uma UE Especifica

```
1. Selecionar sitio
2. Selecionar "UE" como tipo de entidade
3. Clicar em Pesquisar
4. Duplo clique para abrir imagem
```

### 3. Identificar Imagens Nao Catalogadas

```
1. Selecionar sitio (ou todos)
2. Ativar "Apenas sem etiqueta"
3. Clicar em Pesquisar
4. Para cada resultado:
   - Abrir imagem
   - Identificar conteudo
   - Associar pelo Gestor de Media
```

## Exportacao

### Exportacao de Imagem Individual

1. Selecionar imagem nos resultados
2. Clicar em **"Exportar imagem"** ou menu de contexto
3. Selecionar destino
4. Guardar

### Exportacao Multipla

Para exportar varias imagens, utilizar a funcao dedicada **Exportar Imagens** (Tutorial 24).

## Boas Praticas

### 1. Pesquisa Eficiente

- Utilizar filtros especificos para resultados direcionados
- Comecar com filtros amplos, depois restringir
- Utilizar pesquisa sem etiqueta periodicamente

### 2. Organizacao

- Catalogar imagens sem etiqueta regularmente
- Verificar associacoes apos importacao
- Manter nomenclatura consistente

## Resolucao de Problemas

### Sem Resultados

**Causas**:
- Filtros demasiado restritivos
- Sem imagens para os criterios

**Solucoes**:
- Alargar filtros
- Verificar que os dados existem

### Imagem Nao Visualizavel

**Causas**:
- Ficheiro nao encontrado
- Formato nao suportado

**Solucoes**:
- Verificar caminho do ficheiro
- Verificar formato da imagem

## Referencias

### Ficheiros Fonte
- `tabs/Image_search.py` - Interface de pesquisa
- `gui/ui/pyarchinit_image_search_dialog.ui` - Disposicao da UI

### Base de Dados
- `media_table` - Dados de media
- `media_to_entity_table` - Associacoes

---

## Tutorial em Video

### Pesquisa de Imagens
`[Placeholder: video_ricerca_immagini.mp4]`

**Conteudos**:
- Utilizacao de filtros
- Pesquisa avancada
- Exportacao de resultados

**Duracao prevista**: 8-10 minutos

---

*Ultima atualizacao: janeiro de 2026*

<!-- ISSUE8-README-BEGIN -->
# Xô El Niño — Proposta de integração do Agente de Locais Seguros (#8)

**Entrega acadêmica.** A proposta reaproveita o Atlas e as informações do Agente de Impacto Territorial (#6), evitando duplicação da infraestrutura geográfica. Integração #6 → #8 homologada; integração com Monitoramento, Previsão, Orquestrador e frontend proposta para revisão da equipe.

- [README completo do Agente de Locais Seguros: implementação, integração, 14 endpoints, glossário e execução](docs/safe_places/README.md)
- [Documentação consolidada](docs/AGENTE_LOCAIS_SEGUROS_CONSOLIDADO.md)
- [Especificação OpenAPI](docs/safe_places_openapi_0_3_0.json)
- [Vídeo explicativo — primeira versão com voz sintetizada e áudio tratado](https://drive.google.com/file/d/1C-REZJeflAS-xxEO1JmNTFqoqKJSho1_/view?usp=drivesdk)
- [Proposta de frontend](docs/safe_places/frontend_locais_seguros.png)

## Como funciona
O #6 recebe a previsão demonstrativa e seleciona áreas do Atlas. O #8 recebe o relatório original, a origem e o perfil familiar; aplica restrições a uma rede de vias, busca caminhos com Dijkstra e classifica alternativas por distância, vagas simuladas e aproximação geométrica. Um **nó** é um ponto de conexão viária; uma **aresta** é uma ligação direcionada entre nós. O grafo tem 111.616 nós e 247.880 arestas; 20 candidatos geográficos, 57 hipóteses de conexão, 92 testes aprovados e 14 operações HTTP. O serviço também oferece orientações e fila de auxílio local em SQLite.

## Integração sugerida
Monitoramento → Previsão → Impacto Territorial → Locais Seguros → Orquestrador / frontend (fluxo lógico; o Orquestrador pode coordenar as chamadas). O #6 disponibiliza `POST /territorial/v2/analyze` na porta 8006. Encaminhar o relatório completo, perfil e origem ao #8 na porta 8008, `POST /safe-places/recommend`. A rota `/context` não calcula caminhos. O backend intermediário deve manter `X-Simulation-Token` fora do navegador; o frontend usa GeoJSON e respostas da API, não o grafo ou PBF. O README completo contém o contrato, exemplos, todos os endpoints e os detalhes dos demais agentes.

![Proposta de frontend acadêmico baseada no evento homologado](docs/safe_places/frontend_locais_seguros.png)

**Limitações:** equipamentos não são abrigos oficiais; caminhos terminam em nós de aproximação, não entradas confirmadas. Capacidade, ocupação, prioridade e disponibilidade são simuladas; cotas hidráulicas e acessibilidade real não confirmadas. Não há alerta, reserva nem despacho real. As adaptações e a integração completa precisam de aceite da equipe/mentores. A branch #8 deriva da #6; preservar a ordem de integração antes do merge na main.

A seção histórica do Impacto Territorial abaixo foi preservada. Para sua implementação consolidada, utilizar [o guia atual do #6](docs/AGENTE_IMPACTO_TERRITORIAL_CONSOLIDADO.md); descrições de entregas anteriores não substituem o contrato atual.

<!-- ISSUE8-README-END -->


## Agente de Impacto Territorial - Documentacao Consolidada

[Guia completo do Agente de Impacto Territorial](docs/AGENTE_IMPACTO_TERRITORIAL_CONSOLIDADO.md)

# Xô El Niño — Agente de Impacto Territorial (#6)

**Atlas Territorial V1 | Entrega parcial para integração acadêmica.** Branch `feature/issue-6-impacto-territorial-v1`. Não é um sistema operacional de alerta, previsão de inundação ou evacuação.

**Desenvolvimento do frontend:** [guia de integração passo a passo (seção 3.1)](#31-guia-de-integração-para-o-frontend-unificado-agentes-6-e-10).

## 1. Objetivo

Cruzar dados de previsão com informações territoriais para apoiar o protótipo de análise de exposição. Nesta entrega, duas funcionalidades coexistem: o motor demonstrativo original, com dados fictícios em `demo_data/`, e o novo Atlas estático, com bases geográficas reais. Não existe ainda associação automática entre os dois.

| Indicador do Atlas | Resultado |
|---|---:|
| Microbacias PCJ | 4 (1736, 1774, 1783, 2731) |
| Área das microbacias | 68,063 km² |
| Trechos hidrográficos | 4 (Serafim e Proença) |
| Polígonos de suscetibilidade | 171 |
| Área suscetível (união) | 8,691 km² |
| Setores únicos da base IBGE | 2.592 |
| Setores intersectados | 137 |
| Exposição estática estimada | 13.931 habitantes |
| Resolução horizontal do MDT | 5 m |
| Cobertura altimétrica dos polígonos | 99,975% dos centros de pixels |

## 2. Instalar e executar

Pré-requisitos: Git, Python 3.11 ou 3.12 recomendado, PowerShell no Windows. Sem QGIS para consumir a API. Na raiz do repositório:

```powershell
git clone --branch feature/issue-6-impacto-territorial-v1 --single-branch https://github.com/jhenyferssouza/Agente-Orthus.git
Set-Location Agente-Orthus
py -3 -m venv .venv
$Python = ".\.venv\Scripts\python.exe"
& $Python -m pip install -r requirements-territorial.txt
& $Python -m pytest -q tests/test_territorial.py tests/test_atlas_v1.py
& $Python -m uvicorn agents.territorial.api:app --host 127.0.0.1 --port 8006
```

Se já tiver o clone, use a branch correta e `git pull --ff-only`, sem clonar de novo. Em Linux/macOS use `python3 -m venv .venv` e `.venv/bin/python` no lugar do executável Windows. Os comandos pressupõem que o pacote de publicação já foi enviado à branch. Não exponha o servidor publicamente. Cada colega que executar localmente terá sua própria instância; 127.0.0.1 não é um endereço compartilhado.

## 3. API e exemplos

Swagger: http://127.0.0.1:8006/docs . OpenAPI: http://127.0.0.1:8006/openapi.json .

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/health` | Saúde da API |
| POST | `/territorial/analyze` | Motor original de demonstração; catálogo fictício |
| GET | `/territorial/atlas` | Resumo real estático |
| GET | `/territorial/atlas/areas` | GeoJSON real estático |

Em outro PowerShell (na raiz do repo):

```powershell
$Base = 'http://127.0.0.1:8006'
Invoke-RestMethod "$Base/health"
$Atlas = Invoke-RestMethod "$Base/territorial/atlas"
$Atlas | ConvertTo-Json -Depth 10
$Areas = Invoke-RestMethod "$Base/territorial/atlas/areas"
$Areas.features.Count # 171
$Areas.features[0].properties
Invoke-RestMethod -Method Post -Uri "$Base/territorial/analyze" -ContentType 'application/json' -InFile '.\forecast_demo.json' | ConvertTo-Json -Depth 20
```

`GET /territorial/atlas` retorna `cenario`, `tipo`, `poligonos`, `setores_intersectados`, `pop_est_area_susc`, `pop_est_por_classe`, `pop_est_por_microbacia`, cobertura e limitações. `tempo_chegada` e `cota_absoluta_prevista` são null. `GET /territorial/atlas/areas` retorna `FeatureCollection` com longitude, latitude (EPSG:4326), `tipo=suscetibilidade_estatica_nao_previsao` e `external_public_alert_permitted=false`. A API original rejeita estação não cadastrada ou uso real de catálogo demonstrativo (HTTP 422); o Atlas não altera esse comportamento.

## 3.1. Guia de integração para o frontend unificado (Agentes #6 e #10)

**Comece aqui se você está desenvolvendo a interface do Xô El Niño.** Não é necessário instalar QGIS, executar geoprocessamento ou copiar código Python para o navegador. A versão atual oferece duas fontes distintas: Atlas real estático e análise de evento demonstrativa com catálogo fictício. Ainda não há associação dinâmica entre ambas.

### Passo 1 — Escolher como consumir os dados

| Modalidade | Quando utilizar | O que é necessário |
|---|---|---|
| API via orquestrador/backend (recomendada) | Integração de todos os agentes | URL do serviço #6, contratos HTTP e rotas intermediárias acordadas com #10; nenhum arquivo geográfico no frontend |
| API via proxy local | Desenvolvimento antes de finalizar o #10 | Executar o #6 localmente conforme seção 2 e configurar proxy no servidor do frontend |
| Atlas offline | Construir mapa e dashboard sem executar o Python | Dois arquivos: [resumo_atlas.json](agents/territorial/atlas_data/resumo_atlas.json) e [atlas_suscetibilidade_v3.geojson](agents/territorial/atlas_data/atlas_suscetibilidade_v3.geojson) |

### Passo 2 — Arquivos necessários e responsabilidades

| Caminho nesta branch | Uso | Onde fica |
|---|---|---|
| [`agents/territorial/atlas_data/resumo_atlas.json`](agents/territorial/atlas_data/resumo_atlas.json) | Indicadores consolidados do Atlas | Backend; copiar para frontend somente no modo offline |
| [`agents/territorial/atlas_data/atlas_suscetibilidade_v3.geojson`](agents/territorial/atlas_data/atlas_suscetibilidade_v3.geojson) | 171 polígonos geográficos | Backend; copiar para frontend somente no modo offline |
| [`forecast_demo.json`](forecast_demo.json) | Payload de exemplo do POST | Fixture de desenvolvimento/testes, não previsão atual |
| [`docs/atlas_v1/CONTRATO_INTEGRACAO.md`](docs/atlas_v1/CONTRATO_INTEGRACAO.md) | Semântica e proposta de integração | Documentação |
| [`docs/atlas_v1/station_mapping.proposta.json`](docs/atlas_v1/station_mapping.proposta.json) | Associação proposta da estação ao cenário | Documentação; não é configuração executada pela API |
| [`agents/territorial/models.py`](agents/territorial/models.py) | Schemas Pydantic do POST | Backend; referência para tipos do frontend |
| [`agents/territorial/`](agents/territorial/) e [`agents/__init__.py`](agents/__init__.py) | Serviço Python completo, incluindo `api.py`, `atlas_router.py`, `engine.py`, `models.py`, `__init__.py`, `atlas_data/` e `demo_data/` | Backend, somente se for executar o serviço; manter a estrutura |
| [`requirements-territorial.txt`](requirements-territorial.txt) | Dependências Python | Backend |

Não são necessários no navegador: GeoPackages, QML, GeoTIFF, CSV, QGZ ou script de processamento geográfico. Não copiar `demo_data/` para representar áreas reais. A pasta `demo_data/` contém quatro GeoJSON fictícios indispensáveis ao motor demonstrativo, que carrega o catálogo ao iniciar a API, mesmo quando se deseja usar apenas os GETs.

### Passo 3 — Executar e testar o backend

Em um terminal separado, na raiz do clone do #6, execute os comandos da seção 2. Se já estiver instalado:

```powershell
& .\.venv\Scripts\python.exe -m uvicorn agents.territorial.api:app --host 127.0.0.1 --port 8006
```

Abra http://127.0.0.1:8006/docs e teste os quatro endpoints. Consulte também http://127.0.0.1:8006/openapi.json para os schemas do POST. Os GETs retornam JSON lido dos arquivos (não possuem modelos de resposta Pydantic detalhados no código atual); use os arquivos acima como referência dos campos. Não confunda `127.0.0.1` de um computador com o de outro. Se o orquestrador rodar em container ou outro host, configure uma URL acessível a ele pela rede interna, com a equipe; não exponha a API experimental publicamente.

### Passo 4 — Configurar proxy e chamadas do frontend

O serviço FastAPI atual não configura CORS. Chamadas diretas de uma página em outra origem (por exemplo localhost:3000 para localhost:8006) podem ser bloqueadas pelo navegador. Prefira chamadas de mesma origem via backend/proxy, sem desabilitar segurança do navegador. Em produção acadêmica, o #10 ou backend do frontend deve encaminhar as rotas para o serviço #6; os caminhos abaixo são uma **convenção sugerida**, ainda não implementada no #10.

| Rota sugerida no frontend | Encaminhar ao #6 |
|---|---|
| `GET /api/territorial/health` | `GET /health` |
| `GET /api/territorial/atlas` | `GET /territorial/atlas` |
| `GET /api/territorial/atlas/areas` | `GET /territorial/atlas/areas` |
| `POST /api/territorial/analyze` | `POST /territorial/analyze` |

Exemplo **opcional** se o frontend utilizar Vite: acrescente a configuração `server.proxy` ao arquivo `vite.config.js` existente, sem substituir plugins e demais configurações. Em Next.js, outro framework ou ambiente de deploy, configure o equivalente no servidor; o proxy de desenvolvimento do Vite não funciona automaticamente no build publicado.

```js
// Dentro do objeto de configuração existente do Vite:
server: {
  proxy: {
    '/api/territorial': {
      target: 'http://127.0.0.1:8006',
      changeOrigin: true,
      rewrite: (path) => path.replace(
        /^\/api\/territorial(?=\/)/,
        path.startsWith('/api/territorial/health') ? '' : '/territorial'
      )
    }
  }
}
```

Exemplo JavaScript independente de framework (crie `src/services/territorial.js` no projeto do frontend, adaptando a pasta à estrutura adotada):

```js
const BASE = '/api/territorial'; // rotas do proxy acordadas com a equipe

async function request(path, options = {}) {
  const response = await fetch(`${BASE}${path}`, {
    ...options,
    headers: { Accept: 'application/json', ...options.headers }
  });
  if (!response.ok) {
    const error = new Error(`Agente #6: HTTP ${response.status}`);
    error.status = response.status;
    throw error;
  }
  return response.json();
}

export const territorialHealth = () => request('/health');
export const getAtlasSummary = () => request('/atlas');
export const getAtlasAreas = () => request('/atlas/areas');
export const analyzeTerritorial = (forecast) => request('/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(forecast)
});

export async function loadAtlas() {
  const [summary, areas] = await Promise.all([
    getAtlasSummary(), getAtlasAreas()
  ]);
  return { summary, areas };
}
```

Chame `loadAtlas()` ao abrir a tela territorial. Exiba estados de carregamento, sucesso e erro; se falhar, ofereça nova tentativa e não apresente valores zerados como se fossem respostas reais. `POST` somente quando houver previsão válida do #5/#10 ou quando o usuário iniciar a demonstração com `forecast_demo.json`. O exemplo não implementa a interface inteira nem presume um framework.

### Passo 5 — Montar o dashboard com o resumo do Atlas

`GET /territorial/atlas` retorna os seguintes campos (nomes exatos):

| Campo | Exemplo da V1 | Exibição recomendada |
|---|---|---|
| `cenario` | `serafim_proenca` | Cenário territorial |
| `tipo` | `suscetibilidade_estatica_nao_previsao` | Identificação permanente da natureza dos dados |
| `poligonos` | 171 | Áreas suscetíveis mapeadas |
| `area_susc_km2_uniao` | 8.690990272577958 | 8,691 km² |
| `setores_intersectados` | 137 | Setores censitários intersectados |
| `pop_est_area_susc` | 13931.190629604233 | ≈ 13.931 habitantes potencialmente expostos às áreas mapeadas |
| `pop_est_por_classe` | objeto com chaves `Alta`, `Media`, `Baixa` | Gráfico por classe de suscetibilidade |
| `pop_est_por_microbacia` | objeto com chaves `1736`, `1774`, `1783`, `2731` | Gráfico por microbacia |
| `setores_unicos_base`, `populacao_base` | 2592, 1139047 | Referência da base IBGE completa, não população exposta |
| `poligonos_alt_cob_integral`, `poligonos_alt_cob_parcial` | 159, 12 | Qualidade dos dados |
| `cobertura_agregada_pct` | 99.97497468703976 | Cobertura altimétrica das áreas |
| `alt_min`, `alt_max` | 576.8173828125, 699.748291015625 | Intervalo de elevações nas áreas suscetíveis, não do MDT inteiro |
| `metodo_pop` | texto | Metodologia/limitações |
| `tempo_chegada`, `cota_absoluta_prevista` | `null`, `null` | Não disponível |
| `referencia_vertical_confirmada` | `false` | Referência vertical não confirmada |

Use o total consolidado do resumo para o indicador de população; não some valores de popups arredondados. Arredonde apenas para apresentação (`Intl.NumberFormat('pt-BR')`). Não use a palavra “atingidos” para esse total. A unidade vertical/referência ainda requer confirmação; as estatísticas de elevação não são níveis da água.

### Passo 6 — Exibir o mapa interativo

`GET /territorial/atlas/areas` retorna um `FeatureCollection` com coordenadas GeoJSON `[longitude, latitude]` (CRS84, coordenadas geográficas WGS84), geometrias MultiPolygon e os campos abaixo em `features[].properties`. O arquivo offline não contém os dois campos extras que o router adiciona: `tipo` e `external_public_alert_permitted=false`. Trate-o explicitamente como Atlas estático offline.

| Campo | Uso |
|---|---|
| `id_area` | Identificar o polígono dentro da V1 (não é `zone_id` do POST) |
| `Classe` | `Alta`, `Media`, `Baixa` (atenção à capitalização e à ausência de acento em `Media`) |
| `prioridade_susc` | 3, 2, 1; classe estática, não ordem de chegada da água |
| `pcj_ID` | ID da microbacia |
| `area_susc_m2` | Área em m² |
| `pop_est` | Estimativa populacional estática por polígono |
| `alt_min`, `alt_media`, `alt_mediana`, `alt_max` | Estatísticas de elevação |
| `alt_cob_pct` | Cobertura altimétrica do polígono (%) |

Exemplo opcional com Leaflet, se já instalado no frontend (`npm install leaflet`, importar CSS `leaflet/dist/leaflet.css` e garantir altura do contêiner). Recebe uma instância de mapa inicializada, sem impor o framework da equipe. Os dados podem vir da API ou do arquivo offline. `L.geoJSON` interpreta a ordem das coordenadas; não inverta os pares manualmente.

```js
const colors = { Alta: '#DC2626', Media: '#F59E0B', Baixa: '#F5E69C' };
const fmt = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });

export function addAtlasLayer(L, map, areas) {
  const layer = L.geoJSON(areas, {
    style: ({ properties: p }) => ({
      color: '#555555', weight: 1,
      fillColor: colors[p.Classe] ?? '#888888', fillOpacity: 0.75
    }),
    onEachFeature: (feature, item) => {
      const p = feature.properties;
      const popup = document.createElement('div');
      popup.textContent = `Área ${p.id_area} | Suscetibilidade: ${p.Classe === 'Media' ? 'Média' : p.Classe} | PCJ ${p.pcj_ID} | Exposição estática estimada: ${p.pop_est == null ? 'Indisponível' : fmt.format(p.pop_est)} | Cobertura altimétrica: ${p.alt_cob_pct == null ? 'Indisponível' : p.alt_cob_pct.toFixed(2) + '%'}`;
      item.bindPopup(popup);
    }
  }).addTo(map);
  if (layer.getBounds().isValid()) map.fitBounds(layer.getBounds());
  return layer;
}
```

Legenda: Alta vermelho `#DC2626`, Média laranja `#F59E0B`, Baixa amarelo-claro `#F5E69C`, desconhecida cinza. Título: **Suscetibilidade a inundações — Atlas estático SGB/IBGE/PCJ**. Exiba o aviso de protótipo acadêmico. Não desenhe os polígonos como mancha de inundação prevista. A API V1 não fornece camadas GeoJSON de hidrografia separada, ruas, bairros, escolas, UBS ou raster do MDT; os GPKG de hidrografia estão no pacote geográfico para QGIS. Não é necessário mostrar mapa-base para visualizar os polígonos; se usar provedor externo, respeite seus termos e atribuição. Ao atualizar a tela, remova a camada anterior para não duplicar feições.

### Passo 7 — Integrar a previsão e os resultados simulados

O #5/#10 envia o `ForecastRequest` ao POST. Use o [exemplo vigente](forecast_demo.json), com `event_id`, `station_id`, `issued_at` com fuso, `environment: simulation`, `measurement_reference: relative_sensor_cm` e `points` (horizontes crescentes, únicos, iniciando em zero, máximo 360 minutos). Cada ponto contém `level_cm` e opcionalmente `overflow_probability`, `low_level_cm`, `high_level_cm`. A probabilidade é de 0 a 1. Não acrescentar `scenario_id` à raiz do POST atual: o modelo rejeita campos extras.

O `TerritorialReport` retornado pelo POST tem:

| Campo | Como mostrar |
|---|---|
| `event_id`, `station_id`, `environment`, `assessed_at` | Correlação do evento e contexto de simulação |
| `classification` | `potential_exposure` ou `no_mapped_exposure` (somente catálogo demonstrativo) |
| `affected_zones[]` | Tabela de zonas fictícias, com `zone_id`, `neighborhood`, `risk_class`, `threshold_level_cm`, `crossing_time_minutes`, `population_estimate`, `streets`, `critical_facilities`, `mapping_source`, `estimate_type` |
| `total_population_estimate` | Total do evento demonstrativo, distinto do Atlas real |
| `impacted_streets`, `critical_facilities` | Listas fictícias do motor atual |
| `data_sources`, `limitations` | Fontes e avisos obrigatórios |
| `is_hydraulic_flood_extent`, `physical_water_arrival_time_available`, `external_public_alert_permitted` | Flags falsas no protótipo atual |

Mostre esses resultados em painel separado, identificado como **Simulação de evento — dados fictícios**. `crossing_time_minutes` é tempo até cruzar um limiar da estação, não tempo de chegada da água. Não combine `zone_id` fictício com `id_area` real, nem aplique o nível em cm diretamente ao MDT. A ausência de zonas no POST não comprova segurança. O POST não retorna geometrias das zonas; não realce automaticamente os polígonos reais a partir dele.

Proposta de correlação (a aprovar): `WOKWI-RIO-01` + `simulation` → `serafim_proenca` → PCJ `1736`, `1774`, `1783`, `2731`. O identificador não representa sensor instalado. Os GETs não recebem evento/estação; o #10 deve manter o `event_id` comum, separar os dados estáticos dos resultados do evento e resolver o cenário em configuração própria quando a equipe aprovar o contrato. Nenhuma associação física ou seleção dinâmica de áreas está implementada. O #8 não deve tratar polígonos fora do Atlas como locais seguros.

### Passo 8 — Alternativa offline para começar hoje

Copie somente os dois arquivos reais indicados no Passo 2 para, por exemplo, `public/data/territorial/` no frontend (se o framework servir a pasta `public` na raiz; ajuste para o framework e base path do deploy). Preserve a versão e as condições de redistribuição registradas na seção 5. Não use URLs `raw` do GitHub como dependência permanente da aplicação.

```js
async function loadOfflineAtlas() {
  async function read(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Atlas offline: HTTP ${response.status}`);
    return response.json();
  }
  const [summary, areas] = await Promise.all([
    read('/data/territorial/resumo_atlas.json'),
    read('/data/territorial/atlas_suscetibilidade_v3.geojson')
  ]);
  return { summary, areas, source: 'offline' };
}
```

Rotule o modo como “Atlas estático offline — V1”. Este modo não executa o POST, não informa saúde do backend e não simula previsão por si só. Quando o serviço estiver disponível, troque o carregador offline pelo `loadAtlas()` do Passo 4. Não faça fallback silencioso de evento para dados estáticos.

### Passo 9 — Checklist de homologação do frontend

- [ ] API iniciada e `GET /health` com `status: ok`; no modo offline, indicar API não consultada.
- [ ] Dashboard exibe 171 polígonos, 137 setores, 8,691 km² e ≈13.931 habitantes de exposição estática.
- [ ] Mapa exibe 171 polígonos de Campinas, com as três cores e zoom correto; popups usam os campos reais.
- [ ] POST com `forecast_demo.json` retorna o mesmo `event_id` e `station_id`; dados demonstrativos ficam separados do Atlas real.
- [ ] Estação desconhecida, payload inválido (HTTP 422), falhas de rede/5xx e indisponibilidade exibem mensagens claras, sem assumir risco zero.
- [ ] Campos `null` aparecem como indisponíveis; nenhuma cota absoluta, tempo de chegada ou rota segura é inventada.
- [ ] `external_public_alert_permitted=false` é respeitado; não habilitar emissão de alertas públicos. Para o resumo e offline, ausência da flag não implica permissão.
- [ ] #10 e frontend alinham URL/rotas, contrato, versão, `event_id` e associação proposta da estação; nenhuma integração do #10 é considerada implementada apenas por este guia.


## 4. Arquivos e QGIS

- `agents/territorial/atlas_router.py`: rotas adicionais.
- `agents/territorial/atlas_data/`: GeoJSON e resumo JSON, lidos pela API.
- `data/territorial/atlas_v1/`: 3 GeoPackages, QML correspondentes e CSV, para QGIS/análise.
- `docs/atlas_v1/CONTRATO_INTEGRACAO.md`: proposta de contrato.
- `docs/atlas_v1/station_mapping.proposta.json`: associação lógica proposta, não executável.
- `docs/atlas_v1/PROCESSAMENTO.md`: detalhes da metodologia; `gerar_atlas_referencia.py`: registro do processamento original, não é um instalador nem executável autossuficiente (requer fontes e caminhos originais).
- `tests/test_atlas_v1.py`: testes do Atlas.

No QGIS 3.44, arraste os GPKG da pasta de dados, mantendo os QML ao lado. Caso necessário use Properties > Style > Load Style. Hidrografia corrigida acima do Atlas; população em camada separada. O MDT original/recortado e o projeto QGZ local não são necessários para a API e não estão incluídos nesta publicação. O GeoPackage está em EPSG:31983, com áreas em m²/km². Campos `alt_n`, `alt_n_total`, `alt_cob_pct`, `alt_min`, `alt_media`, `alt_mediana`, `alt_max`, `pop_est`, `n_setores`; GeoJSON contém subconjunto dos atributos. `id_area` é identificador dentro desta versão; não usar como identificador permanente entre versões sem controle.

## 5. Fontes, métodos e limites

- SGB/CPRM: carta de suscetibilidade de Campinas (2015), MDT 5 m, [registro da carta](https://rigeo.sgb.gov.br/items/8d04f349-ba43-483b-8100-d48c405808ce).
- IBGE: [Censo 2022](https://www.ibge.gov.br/estatisticas/sociais/populacao/22827-censo-demografico-2022.html?edicao=41852&t=downloads), malha e agregados por setor.
- PCJ: base regional de microbacias usada no QGIS; hidrografia do projeto, SRC corrigido a partir da atribuição EPSG:3857. URL/versão/licença exatas dessas bases ainda precisam ser registradas e conferidas antes da redistribuição pública. Confirmar também as condições de redistribuição SGB e IBGE; este pacote não concede licença sobre dados de terceiros.
- Estatísticas zonais: centros de pixel, excluindo NoData, sem interpolação. 159 polígonos com cobertura integral, 12 parcial. Referência e precisão vertical ainda não confirmadas. Não comparar cm do sensor com elevação do MDT.
- População: consolidar por CD_SETOR; estimar população pela fração da área do setor intersectada pela união das áreas suscetíveis. Hipótese uniforme, não localização real de pessoas. Não somar estimativas já arredondadas. Não há cadastro nominal. Não representa pessoas efetivamente atingidas, vítimas ou desabrigados.

## 6. Integração entre agentes

Ver [contrato proposto](docs/atlas_v1/CONTRATO_INTEGRACAO.md) e [configuração de cenário proposta](docs/atlas_v1/station_mapping.proposta.json). Reutilizamos como sugestão `WOKWI-RIO-01` do exemplo vigente; associação com Serafim/Proença é lógica e não representa sensor instalado. Não adicionar campos extras ao POST vigente. O #8 pode consumir o Atlas estático para testes acadêmicos, mas não deve inferir segurança de destinos/rotas, cota prevista ou tempo de chegada da água. `external_public_alert_permitted=false` deve ser respeitado.

## 7. Situação e próximos passos

Cinco das seis etapas de preparação geográfica concluídas para o protótipo. Pendentes: ruas, bairros, escolas, UBS, indicadores agregados de vulnerabilidade (sem dados pessoais), cotas históricas/calibração, associação dinâmica simulada acordada, teste integrado e revisão dos critérios. Tempo físico de chegada exige modelagem/medição hidráulica apropriada; não confundir com cruzamento de limiar. A Issue #6 permanece aberta.

- [Issue #6](https://github.com/jhenyferssouza/Agente-Orthus/issues/6)
- [Issue #8](https://github.com/jhenyferssouza/Agente-Orthus/issues/8)
- [Documentação do motor demonstrativo original](docs/AGENTE_IMPACTO_TERRITORIAL.md)

## Atlas Territorial V2 — integracao demonstrativa

[Guia de integracao V2](docs/atlas_v2/README.md)

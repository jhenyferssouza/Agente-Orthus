# Xô El Niño — Agente de Impacto Territorial (#6)

**Atlas Territorial V1 | Entrega parcial para integração acadêmica.** Branch `feature/issue-6-impacto-territorial-v1`. Não é um sistema operacional de alerta, previsão de inundação ou evacuação.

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

# Xô El Niño — Agente de Locais Seguros (#8)

## Entrega inicial — etapas 01 e 02

Protótipo acadêmico dependente do Atlas Territorial da Issue #6. Não é um serviço de evacuação, nem indica abrigos ou rotas reais seguras. O catálogo é uma seleção de **locais candidatos a investigação**, não uma lista de abrigos aprovados.

### Integração

- Base de desenvolvimento: `feature/issue-6-impacto-territorial-v1`.
- Branch: `feature/issue-8-locais-seguros-v1`.
- Serviço separado: `agents.safe_places.api:app`, porta proposta 8008.
- A API #6 permanece intacta na porta 8006. O orquestrador encaminha o JSON completo retornado por `POST /territorial/v2/analyze` em `territorial_report`.
- O SHA-256 do Atlas e os 171 IDs são validados. O agente aceita apenas cenário `serafim_proenca`, estação simulada `WOKWI-RIO-01`, `environment=simulation` e relatório não hidráulico. A cota absoluta e o tempo físico são nulos. IDs de áreas devem ser únicos e existentes.
- `origin` é opcional, com `longitude` e `latitude` em WGS84; limitada a 2 km da união das áreas do Atlas no piloto. `profile` é opcional: `party_size`, `mobility` (unknown/walking/reduced/wheelchair/assisted), `needs_accessible_destination`, `pets_count`. Não enviar nomes, endereços pessoais, contatos ou dados clínicos.
- O contexto é somente uma validação de integração e associação espacial; não autentica a origem do relatório. Usar rede local/proxy autorizado, nunca expor publicamente.

| Método e rota | Resultado |
|---|---|
| GET /health | Estado do Atlas, catálogo e roteamento (degraded antes da coleta) |
| GET /safe-places/summary | Cenário, hash, contagens e limitações |
| GET /safe-places/shelters | GeoJSON de candidatos, não abrigos confirmados |
| GET /safe-places/shelters/{candidate_id} | Detalhe de candidato |
| POST /safe-places/context | Validação do relatório #6 e distâncias planas dos candidatos às áreas selecionadas; principal e alternativa nulos |

As rotas de recomendação, gestão de ocupação e fila de ajuda ainda não foram implementadas. Não utilizar a distância plana como distância por rota. O serviço não possui CORS, autenticação nem despacho operacional.

### Coleta e processamento

`python scripts/safe_places/collect_candidates.py --mdt <raster municipal> --output <nova pasta>`

O script consulta Overpass/OSM por equipamentos com nome (escolas, centros comunitários, instalações esportivas etc.), dentro da caixa envolvente da união do Atlas acrescida de 2 km. Filtra em EPSG:31983 pela distância real plana ao Atlas completo, exclui pontos sobre os polígonos estáticos, deduplica nome e coordenada arredondada e seleciona até 20 candidatos com diversidade espacial simples por quadrícula de 1 km. Não é um ranking de segurança, nem uma lista exaustiva de equipamentos. O município não é confirmado por limite municipal; o recorte pode ultrapassá-lo. O centro de um polígono OSM não representa sua entrada nem toda a edificação.

Consulta o raster municipal com Rasterio; preserva NoData e ausência de cobertura como null. A referência vertical permanece não confirmada. O MDT recortado pelas microbacias pode não cobrir os destinos; usar o `mdt5.tif` municipal original. Altitude informativa, sem inferir segurança. O resultado contém:

- `osm_query.txt`, `osm_candidates_raw.json` — entrada e rastreabilidade.
- `shelters.geojson` — candidatos reais, atributos operacionais desconhecidos (null), sem confirmação de abrigo.
- `shelters.qml` — estilo azul de candidatos para QGIS, não indicativo de segurança.
- `operational_simulation.json` — capacidade, ocupação, disponibilidade, acessibilidade e pets inteiramente sintéticos, separados do catálogo observado. Ainda não consumidos pelo motor.
- `relatorio_coleta_issue8.json` — contagens, hashes, metadados, limitações.

É possível repetir o processamento offline com `--raw-osm <arquivo>` e nova pasta; conservar a consulta original. Se Overpass falhar, o script termina com erro, não cria catálogo válido. Não versionar os arquivos brutos ou o raster. Para o serviço local, copiar o GeoJSON validado para `agents/safe_places/data/generated/shelters.geojson` (ignorado pelo Git), ou definir `SAFE_PLACES_CATALOG` com caminho absoluto. A publicação posterior do catálogo processado exige revisão de qualidade e licenças. OSM: © OpenStreetMap contributors, ODbL 1.0 — https://www.openstreetmap.org/copyright.

### Homologação inicial

`python -m pytest -v tests/test_safe_places.py` (na raiz com dependências instaladas).
`python -m uvicorn agents.safe_places.api:app --host 127.0.0.1 --port 8008`

Valide `/health`, `/safe-places/summary` e `/safe-places/context` com relatório real da API #6, não com catálogo fictício do POST antigo. Antes da coleta, health retorna degraded. Após a coleta válida, catalog_ready=true, routing_ready=false. Valide nomes, pontos, geometrias, altitudes e cobertura no QGIS; confirme se o ponto representa um equipamento real, sem inferir abrigo. Verifique as fontes municipais antes de qualquer aprovação.

### Critérios e próximos passos

Esta entrega implementa contrato, integração espacial inicial e inventário de candidatos. Ainda não cumpre os critérios de recomendação completa, margem de cota, capacidade operacional, roteamento, personalização, lista de itens ou fila. A etapa 03 coletará grafo viário completo (OSMnx/NetworkX), com acesso, direção, conectividade e geometria de arestas; a etapa 04 implementará filtros obrigatórios, rotas e classificação, sem recomendar quando as restrições não permitirem. Etapa 05: orientações e fila demonstrativa. Etapa 06: testes, documentação e integração.

Critérios adaptados para aceite: cota absoluta/calibração indisponíveis; restrições estáticas do Atlas, não mapa de inundação; locais candidatos não oficialmente confirmados; atributos operacionais simulados; acessibilidade e rotas não verificadas em campo; fila não conectada à Defesa Civil. Nenhum alerta público ou decisão operacional.

### Integridade do Atlas em checkouts Git LF/CRLF
O agente aceita exclusivamente os bytes homologados do Atlas ou sua conversão
CRLF conhecida, validando a representação LF em memória pelo SHA-256 canônico.
A validação não modifica o arquivo do Atlas, o índice ou a configuração Git.
O hash canônico original permanece no contrato com a Issue #6. Alterações
de conteúdo e outros hashes são rejeitados. Esta compatibilidade é do agente
#8; execute o agente #6 na worktree original homologada.

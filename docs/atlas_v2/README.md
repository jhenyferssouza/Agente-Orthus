# Atlas Territorial V2 — integração acadêmica

A V1 permanece inalterada. A V2 acrescenta dados estáticos reais e análise de cenário simulado.
Não usar para alertas públicos, decisões de evacuação ou roteamento operacional.

## Executar
Na raiz do repositório, com o ambiente virtual existente:
`python -m uvicorn agents.territorial.api:app --host 127.0.0.1 --port 8006`
Swagger: http://127.0.0.1:8006/docs. Para frontend remoto, utilizar proxy/backend autorizado;
127.0.0.1 refere-se à máquina que executa a chamada, não à máquina do colega.

## Endpoints
| Método | Rota | Retorno |
|---|---|---|
| GET | /territorial/atlas/v2/summary | Resumos V1, coleta, complemento, configuração e limitações |
| GET | /territorial/atlas/v2/streets | FeatureCollection de trechos OSM |
| GET | /territorial/atlas/v2/localities | Coleções de localidades, interseções e limites UTB |
| GET | /territorial/atlas/v2/facilities | Coleções de ensino candidato e UBS CNES |
| GET | /territorial/atlas/v2/vulnerability | FeatureCollection demográfica parcial |
| GET | /territorial/atlas/v2/areas/{area_id} | Área, demografia, UTBs, localidades, ruas e equipamentos associados |
| POST | /territorial/v2/analyze | Relatório de seleção demonstrativa, áreas ordenadas e entidades associadas |

Os quatro endpoints V1 continuam disponíveis. O POST V2 usa o mesmo ForecastRequest
da V1; enviar forecast_demo.json (JSON, não formulário). Resposta 422 para estação
desconhecida, ambiente real ou contrato inválido. Não enviar alertas externos.
O mapeamento WOKWI-RIO-01 -> serafim_proenca é lógico, não localização de sensor.
A configuração scenario.json define limiares de 150/220/300 cm (alta/média/baixa),
**propostos para demonstração, não calibrados e não aprovados pela equipe**.
Probabilidades são repassadas sem uso como gatilho. Tempo de cruzamento por interpolação
linear não é tempo de chegada da água. Não comparar cm relativos com altitudes absolutas.
A previsão de exemplo seleciona 112 áreas, não uma mancha de inundação.
Frontend: usar selected_area_ids para realçar polígonos de GET /territorial/atlas/areas.
Ruas retornadas podem incluir trechos em outras classes: selected_area_ids indica associação,
e comprimento_m representa o trecho intersectado no Atlas completo, não comprimento inundado.
UBS próximas: distância plana às áreas selecionadas, até 1 km (faixa exploratória).
Campos de cobertura demográfica indicam cobertura espacial, não cobertura populacional.
NULL é indisponível, não zero. População agregada estimada por distribuição uniforme no setor.
O Atlas arquivado tem diferença entre soma e união das áreas inferior a 0,01 m²;
somas por IDs únicos são aproximações, não contagem de pessoas individuais.

## Fontes e limitações
SGB Campinas 2015, PCJ (microbacias), IBGE Censo 2022 e CNEFE,
Prefeitura de Campinas (UTBs/UTRs PD2018), INEP Censo Escolar 2025, CNES 2026-09.
OSM: © OpenStreetMap contributors — https://www.openstreetmap.org/copyright,
ODbL 1.0. Manter dados OSM separados, atribuição e condições de redistribuição;
verificar licenças de todas as fontes antes de publicação pública.
Metadados e relatórios em atlas_v2_data. Não publicar arquivos brutos de endereços.
UTBs não são limites de bairros individuais. CNEFE fornece evidências de localidades.
Ensino: 18 registros candidatos, não 18 escolas validadas; 4 associações nominais INEP.
UBS: 69 cadastradas ativas em setembro/2026, não confirmação de funcionamento atual.
Não há cotas históricas calibradas, referência vertical da estação, tempo físico de chegada,
nem cadastro voluntário real. Idade é indicador agregado parcial, não cadastro de vulneráveis.
Esses requisitos da Issue #6 permanecem parciais/pendentes de aceite de escopo pelo mentor.

## Integração e aceite
Confirmar station_id, ambiente, unidades, horizonte, probabilidade 0–1,
limiares demonstrativos e nomes de campos com #5, #8, #7, #10 e frontend.
Não alterar comportamento V1. Testar simulação sem seleção, seleção parcial e total,
estação desconhecida, ambiente real, NULL, IDs e frontend.
O agente não determina segurança de abrigos/rotas. Não fechar a issue sem aceite explícito
das limitações ou atendimento efetivo dos requisitos restantes.

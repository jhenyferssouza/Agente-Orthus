# Justificativa e Referências do Projeto — Agente-Orthus

## 1. Contextualização e Problema
O Brasil enfrenta um aumento recorrente na frequência e na intensidade de eventos hidrológicos extremos (inundações, enxurradas e alagamentos), impulsionado pelas mudanças climáticas e pela ocupação urbana em áreas vulneráveis. Embora órgãos oficiais como o **CEMADEN** e o **INMET** produzam dados meteorológicos e hidrológicos de alta precisão, existe uma lacuna crítica entre a **previsão técnica** e a **ação efetiva do cidadão**:

1. **Alertas genéricos e pouco acionáveis:** Mensagens tradicionais costumam informar apenas o risco meteorológico ("chuva forte"), sem orientar *o que fazer*, *qual rota segura utilizar* ou *para qual abrigo se deslocar*.
2. **Exclusão de grupos vulneráveis:** Idosos, pessoas com deficiência (PcD) e pessoas com mobilidade reduzida enfrentam barreiras severas em evacuações, pois os sistemas convencionais não filtram abrigos com acessibilidade física (rampas, banheiros adaptados) nem disponibilizam alertas em formatos acessíveis (áudio/SSML e ícones visuais).
3. **Fadiga de alertas (*Alert Fatigue*):** O envio repetitivo e desordenado de notificações reduz a percepção de urgência e leva a população a ignorar avisos críticos.
4. **Riscos pós-evento:** Muitos danos à saúde pública ocorrem após o recuo das águas (doenças de veiculação hídrica, choques elétricos e contaminação), exigindo comunicação estruturada de encerramento.

---

## 2. Por que uma Arquitetura Multiagente?
Para responder a uma crise de enchente em tempo real, é necessário cruzar dados heterogêneos (meteorologia, topografia/impacto urbano, disponibilidade de abrigos e perfil de acessibilidade do cidadão). A divisão do **Agente-Orthus** em agentes especializados (**Previsão**, **Impacto Territorial**, **Locais Seguros**, **Comunicação** e **Supervisor**) garante:

* **Personalização em escala:** Tradução de dados técnicos em instruções claras de até 3 passos, adaptadas ao bairro e às necessidades de cada cidadão.
* **Governança e Segurança (*Human-in-the-Loop*):** Uso de regras determinísticas de controle de frequência (*cooldown*) e exigência de revisão humana obrigatória antes do disparo de alertas de **Emergência**, eliminando riscos de alucinação ou pânico indevido.
* **Auditabilidade e Não-Repúdio:** Registro rastreável de todas as decisões, aprovações e disparos com assinatura criptográfica (`SHA-256`) para prestação de contas da Defesa Civil.

---

## 3. Marcos Legais e Referências Técnicas (Resources)

Este projeto está fundamentado nas seguintes diretrizes nacionais e internacionais de Gestão de Riscos e Desastres:

* **Marco de Sendai para a Redução do Risco de Desastres (ONU / UNDRR, 2015–2030):**
  * *Prioridade 4 e Meta Global G:* Ampliação do acesso a sistemas de alerta precoce multirriscos centrados nas pessoas, com foco explícito na inclusão de pessoas com deficiência e grupos em situação de vulnerabilidade.
* **Iniciativa *Early Warnings for All* (ONU / Organização Meteorológica Mundial — OMM):**
  * Diretriz global que estabelece que sistemas de alerta devem cobrir todo o ciclo ("da detecção à ação comunitária"), garantindo que a mensagem seja compreendida e acionável por quem está em risco.
* **Lei Brasileira de Inclusão da Pessoa com Deficiência — LBI (Lei nº 13.146/2015):**
  * *Art. 10 e Art. 63:* Asseguram o direito à informação acessível e à proteção e socorro prioritários em situações de risco, emergência ou estado de calamidade pública.
* **Política Nacional de Proteção e Defesa Civil — PNPDEC (Lei nº 12.608/2012):**
  * Estabelece o dever do poder público de articular ações de prevenção, mitigação, preparação, resposta e recuperação, integrando sistemas de monitoramento e alerta à comunidade.
* **CEMADEN & Defesa Civil Nacional (Protocolos IDAP / SINPDEC):**
  * Referência técnica para classificação progressiva dos níveis de risco (*Observação, Atenção, Alerta e Emergência*) e protocolos de evacuação preventiva.

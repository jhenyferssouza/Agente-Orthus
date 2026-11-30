# Agente de Comunicação de Alertas (`CommunicationAlertAgent`)

Módulo responsável pela etapa final do fluxo de resposta a emergências hidrológicas do projeto **Agente-Orthus** (Issue #7). Recebe os dados consolidados dos agentes anteriores, personaliza as mensagens por perfil de vulnerabilidade e acessibilidade, aplica políticas antifadiga e exige aprovação humana antes do disparo de alertas críticos.

---

## Arquitetura e Decisões Técnicas

### 1. Abordagem Determinística (Baseada em Regras)
* **Decisão:** O agente foi implementado como um motor de regras determinístico sem uso de LLMs na geração final do texto.
* **Justificativa:** Em cenários de Defesa Civil, é obrigatório garantir previsibilidade total e eliminar qualquer risco de alucinação de endereços de abrigos, rotas de fuga ou orientações médicas pós-enchente.

### 2. Política Antifadiga e Escalada de Risco
Para evitar que o cidadão ignore notificações por excesso de disparos, o agente aplica janelas mínimas de intervalo (*cooldown*) por usuário:

| Nível de Risco | Severidade | Cooldown | Regra de Disparo |
| :--- | :---: | :---: | :--- |
| `OBSERVACAO` | 1 | 360 min (6h) | Envia apenas se o intervalo tiver expirado. |
| `ATENCAO` | 2 | 120 min (2h) | Envia se o intervalo expirou ou se houve escalada. |
| `ALERTA` | 3 | 45 min | Envia se o intervalo expirou ou se houve escalada. |
| `EMERGENCIA` | 4 | 15 min | Vai para fila de **Revisão Humana** obrigatória. |
| `ENCERRAMENTO` | 0 | 0 min | **Rompe qualquer cooldown** e dispara imediatamente. |

* **Escalada imediata:** Se um usuário recebeu um alerta de `ATENCAO` e, 10 minutos depois, o evento sobe para `ALERTA`, o *cooldown* é ignorado e a nova mensagem é enviada imediatamente.

### 3. Acessibilidade e Personalização por Perfil
* **Mobilidade Reduzida (`MOBILIDADE_REDUZIDA`):** Prioriza automaticamente abrigos que contenham `"rampa"` na lista de acessibilidade e adapta o 3º passo da orientação para solicitar transporte adaptado (`"responda AJUDA"`).
* **Formatos Multimodais:** Gera payloads independentes conforme `accessibility_needs`:
  * `texto`: Mensagem objetiva estruturada em até 3 passos acionáveis.
  * `audio`: Marcação **SSML** (`<prosody rate="90%">`) com leitura pausada para leitores de tela e síntese de voz.
  * `icones`: Lista de identificadores visuais padronizados (`ICON_FLOOD_ALERT`, `ICON_SAFE_SHELTER`, etc.).

### 4. Portão de Revisão Humana (*Human-in-the-Loop*)
* Alertas classificados como `EMERGENCIA` não são enviados diretamente. Eles recebem o status `PENDING_HUMAN_REVIEW` e aguardam validação de um operador via `approve_emergency_alert()`, que permite inclusive editar o texto antes da liberação final.

### 5. Auditabilidade e Integridade (SHA-256)
* Todo evento processado (enviado, pendente ou suprimido por fadiga) gera um `AlertRecord` selado com hash criptográfico **SHA-256** (`seal_audit()`), garantindo rastreabilidade e não-repúdio para os relatórios da Defesa Civil (`generate_civil_defense_report()`).

---

## Como Executar os Testes e Exemplos

Certifique-se de que o código principal esteja salvo como `communication_agent.py` e execute:

```bash
python test_communication_agent.py

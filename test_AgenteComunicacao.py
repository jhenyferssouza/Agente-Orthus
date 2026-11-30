import json
from datetime import datetime, timedelta, timezone

from AgenteComunicacao import (
    CommunicationAlertAgent,
    ConsolidatedInput,
    RiskLevel,
    SafeLocation,
    UserPreference,
)


def executar_testes() -> None:
    agent = CommunicationAlertAgent()
    base_time = datetime(2026, 11, 30, 14, 0, tzinfo=timezone.utc)

    # 1. Cadastro simulado de abrigos e cidadãos
    shelters = [
        SafeLocation(
            name="Ginásio Central",
            address="Rua das Flores, 100",
            accessibility=["escada"],
        ),
        SafeLocation(
            name="Escola Municipal Acessível",
            address="Av. Brasil, 500",
            accessibility=["rampa", "banheiro_adaptado"],
        ),
    ]

    users = [
        UserPreference(
            user_id="USR-01",
            area="Jardim América",
            audience_profile="GERAL",
            channels=["whatsapp", "push"],
            accessibility_needs=["texto", "icones"],
        ),
        UserPreference(
            user_id="USR-02",
            area="Jardim América",
            audience_profile="MOBILIDADE_REDUZIDA",
            channels=["whatsapp", "sms"],
            accessibility_needs=["texto", "audio", "icones"],
        ),
        UserPreference(
            user_id="USR-03",
            area="Bairro Alto",  # Fora da área afetada nos testes
            audience_profile="GERAL",
            channels=["push"],
            accessibility_needs=["texto"],
        ),
    ]

    print("=" * 70)
    print("CENÁRIO 1: Alerta de ATENCAO (Filtro geográfico + Acessibilidade)")
    print("=" * 70)
    event_1 = ConsolidatedInput(
        event_id="EVT-2026-001",
        risk_level=RiskLevel.ATENCAO,
        affected_areas=["Jardim América"],
        safe_locations=shelters,
        recommended_routes=["Av. Norte-Sul sentido Centro"],
        alert_justification="Elevação rápida do nível do córrego após 40mm de chuva.",
        target_users=users,
        timestamp=base_time,
    )
    res_1 = agent.process_event(event_1)
    assert len(res_1) == 2, "Deveria gerar apenas 2 alertas (USR-03 está fora da área)"
    for r in res_1:
        print(f" -> Usuário: {r.user_id} | Status: {r.status} | Formatos: {list(r.payloads.keys())}")
        print(f"    Mensagem: {r.payloads.get('text')}\n")

    print("=" * 70)
    print("CENÁRIO 2: Controle Antifadiga (Mesmo risco 15 min depois -> Suprimido)")
    print("=" * 70)
    event_2 = ConsolidatedInput(
        event_id="EVT-2026-001",
        risk_level=RiskLevel.ATENCAO,
        affected_areas=["Jardim América"],
        safe_locations=shelters,
        recommended_routes=["Av. Norte-Sul sentido Centro"],
        alert_justification="Manutenção do nível elevado do córrego.",
        target_users=users,
        timestamp=base_time + timedelta(minutes=15),
    )
    res_2 = agent.process_event(event_2)
    assert len(res_2) == 0, "Deveria bloquear todos os envios pelo cooldown de 120 min"
    print(f"Alertas disparados: {len(res_2)} (bloqueados corretamente pelo cooldown)\n")

    print("=" * 70)
    print("CENÁRIO 3: Escalada para EMERGENCIA (Rompe cooldown + Revisão Humana)")
    print("=" * 70)
    event_3 = ConsolidatedInput(
        event_id="EVT-2026-001",
        risk_level=RiskLevel.EMERGENCIA,
        affected_areas=["Jardim América"],
        safe_locations=shelters,
        recommended_routes=["Av. Norte-Sul sentido Centro"],
        alert_justification="Transbordamento iminente. Evacuação imediata necessária.",
        target_users=users,
        timestamp=base_time + timedelta(minutes=20),
    )
    res_3 = agent.process_event(event_3)
    assert all(r.status == "PENDING_

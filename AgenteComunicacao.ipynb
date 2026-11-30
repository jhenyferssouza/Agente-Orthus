        return generated

    def approve_emergency_alert(self, alert_id: str, reviewer_id: str, edited_text: Optional[str] = None) -> AlertRecord:
        record = self.pending_human_queue.pop(alert_id)
        if edited_text and "text" in record.payloads:
            record.payloads["text"] = edited_text
            if "audio_ssml" in record.payloads:
                record.payloads["audio_ssml"] = f'<speak><prosody rate="90%">{edited_text}</prosody></speak>'

        record.status = "SENT"
        record.reviewer_id = reviewer_id
        record.seal_audit()
        self.user_history[record.user_id] = {
            "risk_level": record.risk_level,
            "sent_at": datetime.now(timezone.utc),
        }
        self.audit_log.append(record)
        return record

    def _dispatch(
        self,
        alert_id: str,
        data: ConsolidatedInput,
        user: UserPreference,
        payloads: Dict[str, object],
        reviewer_id: Optional[str],
    ) -> AlertRecord:
        record = AlertRecord(
            alert_id=alert_id,
            event_id=data.event_id,
            user_id=user.user_id,
            risk_level=data.risk_level,
            status="SENT",
            payloads=payloads,
            channels=user.channels,
            reviewer_id=reviewer_id,
        )
        record.seal_audit()
        self.user_history[user.user_id] = {
            "risk_level": data.risk_level,
            "sent_at": data.timestamp,
        }
        self.audit_log.append(record)
        return record

    def generate_civil_defense_report(self, event_id: str) -> Dict[str, object]:
        event_logs = [r for r in self.audit_log if r.event_id == event_id]
        return {
            "report_generated_at": datetime.now(timezone.utc).isoformat(),
            "event_id": event_id,
            "total_processed": len(event_logs),
            "sent_count": sum(1 for r in event_logs if r.status == "SENT"),
            "pending_human_review": sum(1 for r in event_logs if r.status == "PENDING_HUMAN_REVIEW"),
            "suppressed_by_anti_fatigue": sum(1 for r in event_logs if r.status == "SUPPRESSED_FATIGUE"),
            "audit_hashes": [r.audit_hash for r in event_logs],
        }

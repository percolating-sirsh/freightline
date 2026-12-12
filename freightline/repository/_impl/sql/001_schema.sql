CREATE TABLE IF NOT EXISTS freight_shipments (
    tenant_id text NOT NULL,
    id text NOT NULL,
    record jsonb NOT NULL,
    PRIMARY KEY (tenant_id, id)
);
CREATE TABLE IF NOT EXISTS freight_incidents (
    tenant_id text NOT NULL,
    id text NOT NULL,
    shipment_id text NOT NULL,
    record jsonb NOT NULL,
    PRIMARY KEY (tenant_id, id),
    FOREIGN KEY (tenant_id, shipment_id) REFERENCES freight_shipments(tenant_id, id)
);
CREATE TABLE IF NOT EXISTS freight_approvals (
    tenant_id text NOT NULL,
    id text NOT NULL,
    shipment_id text NOT NULL,
    record jsonb NOT NULL,
    PRIMARY KEY (tenant_id, id),
    FOREIGN KEY (tenant_id, shipment_id) REFERENCES freight_shipments(tenant_id, id)
);
CREATE TABLE IF NOT EXISTS freight_audit (
    tenant_id text NOT NULL,
    id text NOT NULL,
    shipment_id text NOT NULL,
    record jsonb NOT NULL,
    PRIMARY KEY (tenant_id, id),
    FOREIGN KEY (tenant_id, shipment_id) REFERENCES freight_shipments(tenant_id, id)
);
CREATE INDEX IF NOT EXISTS freight_incidents_shipment ON freight_incidents(tenant_id, shipment_id);
CREATE INDEX IF NOT EXISTS freight_approvals_shipment ON freight_approvals(tenant_id, shipment_id);
CREATE INDEX IF NOT EXISTS freight_audit_shipment ON freight_audit(tenant_id, shipment_id);
CREATE OR REPLACE FUNCTION freight_audit_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Freightline audit events are immutable';
END;
$$;
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'freight_audit_immutable_guard') THEN
        CREATE TRIGGER freight_audit_immutable_guard BEFORE UPDATE OR DELETE ON freight_audit
        FOR EACH ROW EXECUTE FUNCTION freight_audit_immutable();
    END IF;
END $$;

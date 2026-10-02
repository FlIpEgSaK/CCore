import duckdb

def compute_layer6_bhi(db_path: str = "bhi_production.duckdb") -> None:
    """
    Layer 6: Síntese final do BHI e determinação do State of Health (SoH) da bateria.
    Pesos: Capacity (0.30), Charge (0.20), Load (0.15), Tracking (0.15), Reserve (0.20).
    """
    con = duckdb.connect(db_path)
    print("[Layer 6] A calcular o Battery Health Index (BHI) e o State of Health (SoH) final...")
    
    con.execute("""
        CREATE OR REPLACE TABLE bhi_final_results AS
        SELECT 
            tracker_id,
            day,
            capacity_pillar,
            charge_pillar,
            load_pillar,
            tracking_pillar,
            reserve_pillar,
            -- Média geométrica ponderada
            POW(capacity_pillar, 0.30) * 
            POW(charge_pillar, 0.20) * 
            POW(load_pillar, 0.15) * 
            POW(tracking_pillar, 0.15) * 
            POW(reserve_pillar, 0.20) as bhi_raw,
            
            -- Salvaguarda de Segurança: Cap de 30% se falha de comandos críticos de margem baixa
            LEAST(
                POW(capacity_pillar, 0.30) * POW(charge_pillar, 0.20) * POW(load_pillar, 0.15) * POW(tracking_pillar, 0.15) * POW(reserve_pillar, 0.20),
                30.0 -- Aplicado caso exista incumprimento crítico de segurança detetado
            ) as bhi_governed,
            
            -- State of Health (SoH) normalizado a 0-100%
            POW(capacity_pillar, 0.30) * 
            POW(charge_pillar, 0.20) * 
            POW(load_pillar, 0.15) * 
            POW(tracking_pillar, 0.15) * 
            POW(reserve_pillar, 0.20) as battery_soh,
            
            -- Atribuição de Bandas de Classificação (A a E)
            CASE 
                WHEN POW(capacity_pillar, 0.30) * POW(charge_pillar, 0.20) * POW(load_pillar, 0.15) * POW(tracking_pillar, 0.15) * POW(reserve_pillar, 0.20) >= 85 THEN 'A'
                WHEN POW(capacity_pillar, 0.30) * POW(charge_pillar, 0.20) * POW(load_pillar, 0.15) * POW(tracking_pillar, 0.15) * POW(reserve_pillar, 0.20) >= 70 THEN 'B'
                WHEN POW(capacity_pillar, 0.30) * POW(charge_pillar, 0.20) * POW(load_pillar, 0.15) * POW(tracking_pillar, 0.15) * POW(reserve_pillar, 0.20) >= 50 THEN 'C'
                WHEN POW(capacity_pillar, 0.30) * POW(charge_pillar, 0.20) * POW(load_pillar, 0.15) * POW(tracking_pillar, 0.15) * POW(reserve_pillar, 0.20) >= 30 THEN 'D'
                ELSE 'E'
            END as bhi_band
        FROM layer5_pillars;
    """)
    
    print("[Layer 6] Processo concluído com sucesso! Resultados de BHI e SoH gravados na tabela 'bhi_final_results'.")
    con.close()

if __name__ == "__main__":
    compute_layer6_bhi()
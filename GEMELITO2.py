# ============================================================
# GEMELITO_CPLUS_v4.py
# ============================================================

import pandas as pd
import json
import matplotlib.pyplot as plt

# -------------------------------
# DATOS BASE DEL CASO ORIGINAL
# -------------------------------
base = {
    "OEE": 0.65,
    "calidad": 0.95,
    "horas_paro_mensual": 20.0,
    "coste_hora_paro": 5000,
    "coste_defectos_mensual": 20000,
    "personal_mantenimiento_personas": 230,
    "salario_anual_personal": 50000
}

base["horas_paro_anual"] = base["horas_paro_mensual"] * 12
base["coste_downtime_anual"] = base["horas_paro_anual"] * base["coste_hora_paro"]
base["coste_defectos_anual"] = base["coste_defectos_mensual"] * 12

# -------------------------------
# ESCENARIOS (A, B, C+)
# -------------------------------
escenarios = [
    {
        "nombre": "A (+20% personal mantenimiento)",
        "capex": 0,
        "opex": 0,
        "extra_staff_pct": 0.20,
        "horas_paro_reduction_pct": 0.25,
        "defect_reduction_pct": 0.00,
        "life": 5,
        "oee_estimado": 0.65
    },
    {
        "nombre": "B (IoT parcial)",
        "capex": 1_000_000,
        "opex": 200_000,
        "horas_paro_reduction_pct": 0.50,
        "defect_reduction_pct": 0.50,
        "life": 5,
        "oee_estimado": 0.78
    },
    {
        "nombre": "C+ (Gemelo Digital Mejorado)",
        "capex": 1_300_000,
        "opex": 250_000,
        "horas_paro_reduction_pct": 0.80,
        "defect_reduction_pct": 0.75,
        "ahorro_energia_anual": 100_000,
        "life": 5,
        "oee_estimado": 0.90
    }
]

# -------------------------------
# FUNCIÓN DE EVALUACIÓN
# -------------------------------
def evaluar(scen):
    horas_paro_anual = base["horas_paro_anual"] * (1 - scen["horas_paro_reduction_pct"])
    coste_downtime = horas_paro_anual * base["coste_hora_paro"]
    coste_defectos = base["coste_defectos_anual"] * (1 - scen["defect_reduction_pct"])
    ahorro_downtime = base["coste_downtime_anual"] - coste_downtime
    ahorro_defectos = base["coste_defectos_anual"] - coste_defectos
    ahorro_energia = scen.get("ahorro_energia_anual", 0)

    extra_staff_cost = 0
    if "extra_staff_pct" in scen:
        extra_staff_cost = base["salario_anual_personal"] * base["personal_mantenimiento_personas"] * scen["extra_staff_pct"]

    capex_anual = scen["capex"] / scen["life"]
    total_costs_annual = capex_anual + scen["opex"] + extra_staff_cost
    total_savings_annual = ahorro_downtime + ahorro_defectos + ahorro_energia
    net_annual_benefit = total_savings_annual - total_costs_annual

    roi = (net_annual_benefit / total_costs_annual * 100) if total_costs_annual else 0
    payback = scen["capex"] / net_annual_benefit if net_annual_benefit > 0 else None

    return {
        "Escenario": scen["nombre"],
        "OEE estimado": f"{scen['oee_estimado']*100:.1f}%",
        "Horas de paro (anual)": round(horas_paro_anual, 1),
        "Coste por paros (USD/año)": round(coste_downtime, 2),
        "Coste por defectos (USD/año)": round(coste_defectos, 2),
        "Ahorro total (USD/año)": round(total_savings_annual, 2),
        "Costo total (USD/año)": round(total_costs_annual, 2),
        "Beneficio neto (USD/año)": round(net_annual_benefit, 2),
        "ROI (%)": round(roi, 1),
        "Payback (años)": round(payback, 1) if payback else "No aplica"
    }

# -------------------------------
# EJECUTAR ESCENARIOS
# -------------------------------
resultados = [evaluar(s) for s in escenarios]
df = pd.DataFrame(resultados)

# -------------------------------
# IMPRESIÓN FORMATEADA
# -------------------------------
print("\n" + "="*65)
print("     RESULTADOS ANUALES POR ESCENARIO (OEE, USD / AÑO)")
print("="*65 + "\n")

for r in resultados:
    print(f"🔹 Escenario: {r['Escenario']}")
    print(f"   ▫ OEE estimado:             {r['OEE estimado']}")
    print(f"   ▫ Horas de paro (anual):    {r['Horas de paro (anual)']:.1f} h")
    print(f"   ▫ Coste por paros:          ${r['Coste por paros (USD/año)']:,.0f}")
    print(f"   ▫ Coste por defectos:       ${r['Coste por defectos (USD/año)']:,.0f}")
    print(f"   ▫ Ahorro total anual:       ${r['Ahorro total (USD/año)']:,.0f}")
    print(f"   ▫ Coste total anual:        ${r['Costo total (USD/año)']:,.0f}")
    print(f"   ▫ Beneficio neto anual:     ${r['Beneficio neto (USD/año)']:,.0f}")
    print(f"   ▫ ROI:                      {r['ROI (%)']}%")
    print(f"   ▫ Payback:                  {r['Payback (años)']}\n")
    print("-"*65)

# -------------------------------
# GUARDAR EN JSON
# -------------------------------
with open("resultados_GEMELITO_CPLUS_v4.json", "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)
print("\n✅ Resultados guardados en 'resultados_GEMELITO_CPLUS_v4.json'")

# -------------------------------
# GRAFICAR ROI Y BENEFICIO NETO
# -------------------------------
plt.figure(figsize=(9, 5))
plt.bar(df["Escenario"], df["ROI (%)"], color=["#b91d47", "#ffc107", "#4caf50"])
plt.title("Comparativa de ROI (%) por Escenario", fontsize=13)
plt.ylabel("ROI (%)")
plt.grid(axis="y", linestyle="--", alpha=0.6)
for i, val in enumerate(df["ROI (%)"]):
    plt.text(i, val + 3, f"{val}%", ha="center", fontsize=10)
plt.tight_layout()
plt.show()

plt.figure(figsize=(9, 5))
plt.bar(df["Escenario"], df["Beneficio neto (USD/año)"], color=["#b91d47", "#ffc107", "#4caf50"])
plt.title("Beneficio Neto Anual (USD)", fontsize=13)
plt.ylabel("USD / año")
plt.grid(axis="y", linestyle="--", alpha=0.6)
for i, val in enumerate(df["Beneficio neto (USD/año)"]):
    plt.text(i, val + 30000, f"${val:,.0f}", ha="center", fontsize=10)
plt.tight_layout()
plt.show()

print("\n✅ Cálculos anuales completos actualizados:")
print("   - OEE A: 65%   (sin mejora significativa)")
print("   - OEE B: 78%   (mejora media con IoT)")
print("   - OEE C+: 90%  (nivel clase mundial con gemelo digital)\n")

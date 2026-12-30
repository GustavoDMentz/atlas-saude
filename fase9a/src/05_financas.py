"""Indicadores corporativos anuais (SEC XBRL, 10-K/20-F). Moeda original. Nada aqui é margem de produto."""
from c9 import *; import pandas as pd
A = {"receita":["RevenueFromContractWithCustomerExcludingAssessedTax","RevenueFromContractWithCustomerIncludingAssessedTax","Revenues","Revenue","SalesRevenueNet","RevenueFromContractsWithCustomers","RevenueFromSaleOfGoods"],
"custo_vendas":["CostOfGoodsAndServicesSold","CostOfSales","CostOfRevenue","CostOfGoodsSold","CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization"],"p_d":["ResearchAndDevelopmentExpense","ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"],"vendas_adm":["SellingGeneralAndAdministrativeExpense","SellingGeneralAndAdministrativeExpense","MarketingAndAdministrativeExpense"],
"lucro_operacional":["OperatingIncomeLoss","ProfitLossFromOperatingActivities"],"lucro_liquido":["NetIncomeLoss","ProfitLossAttributableToOwnersOfParent","ProfitLoss"],"caixa_operacional":["NetCashProvidedByUsedInOperatingActivities","CashFlowsFromUsedInOperatingActivities"],"investimento_fixo":["PaymentsToAcquirePropertyPlantAndEquipment","PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"],"dividendos":["PaymentsOfDividendsCommonStock","PaymentsOfDividends","PaymentsOfOrdinaryDividends","DividendsPaidClassifiedAsFinancingActivities","DividendsPaidToEquityHoldersOfParentClassifiedAsFinancingActivities"],"recompras":["PaymentsForRepurchaseOfCommonStock","PaymentsToAcquireOrRedeemEntitysShares","PurchaseOfTreasuryShares"],"aquisicoes":["PaymentsToAcquireBusinessesNetOfCashAcquired","CashFlowsUsedInObtainingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities"]}
L = []
for f in sorted((BR/"sec").glob("*.json")):
    J = json.load(open(f))["facts"]
    for v, tags in A.items():
        S = {}
        for t in tags:
            for ns in ("us-gaap","ifrs-full"):
                for un, xs in J.get(ns, {}).get(t, {}).get("units", {}).items():
                    if len(un) != 3: continue
                    for x in xs:
                        if x["form"][:4] not in ("10-K","20-F","40-F") or "start" not in x: continue
                        n = (pd.Timestamp(x["end"]) - pd.Timestamp(x["start"])).days
                        if 350 <= n <= 380: 
                            y = pd.Timestamp(x["end"]); y = y.year if y.month > 5 else y.year - 1; k = (y, un); o = S.get(k)
                            if o is None or (o[2] == t and x["filed"] > o[1]): S[k] = (x["val"], x["filed"], t)
        for (y, un), (val, fil, t) in S.items(): L.append((f.stem, y, un, v, val, t))
x = pd.DataFrame(L, columns=["empresa","ano","moeda","item","valor","tag"]); x.to_csv(D9/"financas_longo.csv", index=False)
p = x.pivot_table(index=["empresa","ano","moeda"], columns="item", values="valor", aggfunc="first").reset_index(); p = p[p.ano >= 2010]
p.loc[p.custo_vendas < .05*p.receita, "custo_vendas"] = None; p.loc[p.p_d < .03*p.receita, "p_d"] = None  # etiqueta parcial (Sarepta, Ionis, J&J)
p["margem_bruta"] = 1 - p.custo_vendas/p.receita; p["margem_operacional"] = p.lucro_operacional/p.receita; p["margem_liquida"] = p.lucro_liquido/p.receita; p["pd_receita"] = p.p_d/p.receita; p["vendas_adm_receita"] = p.vendas_adm/p.receita; p["fluxo_livre"] = p.caixa_operacional - p.investimento_fixo.fillna(0); p["devolvido_acionistas"] = p.dividendos.fillna(0) + p.recompras.fillna(0)
T = {"rara":["biomarin","sarepta","ptc","ultragenyx","alnylam","ionis"],"biotecnologia":["vertex","biogen","regeneron","amgen","gilead"]}; p["tipo"] = p.empresa.map({e: t for t, v in T.items() for e in v}).fillna("diversificada")
p.to_csv(D9/"financas.csv", index=False); pd.set_option("display.width", 230, "display.max_columns", 30)
u = p.sort_values("ano").groupby(["empresa","moeda"]).tail(1); print(u[["empresa","ano","moeda","receita","custo_vendas","p_d","lucro_operacional","lucro_liquido","margem_bruta","margem_operacional","pd_receita","fluxo_livre","dividendos","recompras"]].round(2).to_string())

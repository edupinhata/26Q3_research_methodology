"""Read version 1 Portuguese artifacts without rewriting historical files.

Portuguese literals are restricted to this input compatibility boundary.
New program interfaces and generated artifacts use English.
"""
import json


LEGACY_TERMS = {'BigM_fluxo': 'flow_big_m',
 'COMUM': 'STANDARD',
 'EMERGENCIAL': 'EMERGENCY',
 'RAPIDO': 'EXPRESS',
 'adaptativa': 'adaptive',
 'aleatoria': 'random',
 'antecipacao': 'early_delivery',
 'arco_ausente': 'missing_arc',
 'assistente_desta_conversa': 'conversation_assistant',
 'atraso': 'delay',
 'avisos_necessarios_nao_exaustivos': 'necessary_non_exhaustive_warnings',
 'binario': 'binary',
 'bloco': 'block',
 'capacidade': 'capacity',
 'capacidade_diaria_total': 'total_daily_capacity',
 'cartoes': 'cards',
 'conjuntos': 'sets',
 'construcao_s': 'build_seconds',
 'convencoes': 'conventions',
 'cv_demanda_max': 'demand_cv_max',
 'cv_demanda_min': 'demand_cv_min',
 'demanda': 'demand',
 'demanda_minima_total': 'total_minimum_demand',
 'demanda_total': 'total_demand',
 'densidade_producao': 'production_density',
 'densidade_rotas': 'route_density',
 'dia': 'day',
 'diagnostico': 'diagnostics',
 'direto_fallback_explicito': 'explicit_direct_fallback',
 'distribuicao': 'distribution',
 'entrega_por_servico': 'delivery_by_service',
 'erro': 'error',
 'estoque': 'inventory',
 'estoque_inicial': 'initial_inventory',
 'fo_iterativo': 'iterative_fo',
 'fornecedores_minimos': 'minimum_carriers',
 'fracao_minima': 'minimum_fraction',
 'frete': 'freight',
 'graficas': 'plants',
 'ilimitado': 'unbounded',
 'instancia': 'instance',
 'integralidade': 'integrality',
 'inviavel': 'infeasible',
 'janela': 'window',
 'janela_entrega': 'delivery_window',
 'justificativa': 'rationale',
 'lead_time_explicito': 'explicit_lead_time',
 'limite': 'limit',
 'limite_superior_global': 'global_upper_bound',
 'limites_demanda': 'demand_bounds',
 'llm_conversa': 'conversation_llm',
 'lote_ativacao': 'lot_activation',
 'lote_fracao': 'lot_fraction',
 'media_demanda_max': 'demand_mean_max',
 'media_demanda_min': 'demand_mean_min',
 'modelo_da_conversa_intermediado': 'conversation_mediated_model',
 'modelo_da_conversa_intermediado_lote': 'batch_conversation_mediated_model',
 'moeda': 'currency',
 'multiplicadores_frete': 'freight_multipliers',
 'multiplicadores_receita': 'revenue_multipliers',
 'nao_certificada': 'not_certified',
 'nao_executado_sem_inicial_viavel': 'skipped_no_feasible_initial_solution',
 'natureza': 'nature',
 'negativo': 'negative',
 'nivel_servico': 'service_level',
 'numero_operadores': 'carrier_count',
 'objetivo': 'objective',
 'operador_inativo': 'inactive_carrier',
 'operadores': 'operators',
 'otimo_tolerancia': 'optimal_within_tolerance',
 'par_producao_ausente': 'missing_production_pair',
 'parametros': 'parameters',
 'perda_receita_dia': 'daily_revenue_loss',
 'perfil_demanda_sintetico': 'synthetic_demand_profile',
 'periodo': 'period',
 'periodos': 'periods',
 'producao': 'production',
 'proibido': 'forbidden',
 'razao_capacidade': 'capacity_ratio',
 'receita': 'revenue',
 'recuperacao_unica': 'single_recovery',
 'referencia_posterior_aos_comparadores': 'reference_after_comparators',
 'regioes': 'regions',
 'restricoes': 'constraints',
 'segundos': 'seconds',
 'sem_inicial_viavel': 'no_feasible_initial_solution',
 'sem_intervencao': 'no_intervention',
 'sem_solucao_viavel': 'no_feasible_solution',
 'sem_tempo': 'no_time',
 'sintetica_exploratoria_nao_replicacao': 'exploratory_synthetic_not_replication',
 'uma_rodada_completa_sem_melhoria_significativa': 'one_complete_round_without_significant_improvement',
 'variaveis': 'variables',
 'viabilidade': 'feasibility',
 'viavel': 'feasible',
 'volume_minimo_operador': 'minimum_carrier_volume',
 'volume_operador': 'carrier_volume'}

LEGACY_FILENAMES = {
    'instance.json': 'instancia.json',
    'request.json': 'pedido.json',
    'protocol.json': 'protocolo.json',
    'decision.json': 'decisao.json',
    'summary.json': 'resumo.json',
    'initial_rf.json': 'inicial_rf.json',
    'initial_direct.json': 'inicial_direto.json',
    'subsequent_direct_reference.json': 'referencia_direta_posterior.json',
}


def normalize_legacy(value):
    """Translate known legacy fields, values, services, and action identifiers."""
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            translated = LEGACY_TERMS.get(key, key)
            if translated in result:
                raise ValueError(f'Duplicate field after legacy conversion: {translated}')
            result[translated] = normalize_legacy(item)
        return result
    if isinstance(value, list):
        return [normalize_legacy(item) for item in value]
    if isinstance(value, str):
        for old, new in [('periodos_', 'periods_'), ('cartoes_', 'cards_')]:
            if value.startswith(old):
                return new + value[len(old):]
        return LEGACY_TERMS.get(value, value)
    return value


def input_path(folder, name):
    """Prefer the English filename and fall back to its archived name."""
    path = folder / name
    if not path.exists() and name in LEGACY_FILENAMES:
        return folder / LEGACY_FILENAMES[name]
    return path


def read_artifact(folder, name):
    return normalize_legacy(json.loads(input_path(folder, name).read_text()))

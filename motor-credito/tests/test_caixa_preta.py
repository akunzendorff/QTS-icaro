import pytest
from app.schemas import SolicitacaoCredito
from app.service import avaliar_solicitacao_credito

# Particionamento de Equivalência e Valor Limite : IDADE

@pytest.mark.unit
@pytest.mark.blackbox
@pytest.mark.parametrize(
    "idade_invalida, mensagem_esperada",
    [
        (17, "Idade minima permitida e 18 anos."),
        (0, "Idade minima permitida e 18 anos."),
        (-5, "Idade minima permitida e 18 anos."),
        (76, "Idade maxima permitida e 75 anos."),
        (100, "Idade maxima permitida e 75 anos."),
    ],
    ids=["bva_17_abaixo_limite", "zero_idade", "negativo_idade", "bva_76_acima_limite", "cem_anos"]
)
def test_bva_idade_invalida_deve_lancar_erro(idade_invalida: int, mensagem_esperada: str):
    solicitacao = SolicitacaoCredito(
        idade=idade_invalida,
        renda_mensal=5000.0,
        score_serasa=700,
        valor_solicitado=5000.0,
        quantidade_parcelas=12
    )
    with pytest.raises(ValueError, match=mensagem_esperada):
        avaliar_solicitacao_credito(solicitacao)

@pytest.mark.unit
@pytest.mark.blackbox
@pytest.mark.parametrize(
    "idade_valida",
    [18, 19, 45, 74, 75],
    ids = ["bva_18_minimo_exato", "bva_19_um_acima_minimo", "participacao_valida_media", "bva_74_um_abaixo_maximo", "bva_75_maximo_exato"]
)
def test_bva_idade_valida_deve_processar_com_sucesso(idade_valida:int):
    """ Valida valores limites validos para o campo idade """
    solicitacao = SolicitacaoCredito(
        idade=idade_valida,
        renda_mensal=5000.0,
        score_serasa=700,
        valor_solicitado=5000.0,
        quantidade_parcelas=12
    )
    resultado = avaliar_solicitacao_credito(solicitacao)
    assert resultado.status == "APROVADO"
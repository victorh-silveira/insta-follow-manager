"""Exceções de domínio do Insta Follow Manager."""


class DomainError(Exception):
    """Classe base dos erros de domínio."""


class ProfileNotFoundError(DomainError):
    """Indica que o perfil não consta no repositório local."""


class NotFollowingError(DomainError):
    """Indica que a conta já não segue o perfil."""


class NotFollowerError(DomainError):
    """Indica que o perfil não é seguidor da conta."""


class ProfilePersistenceError(DomainError):
    """Indica falha ao acessar ou atualizar os perfis armazenados."""


class GatewayError(DomainError):
    """Indica falha de comunicação com o Instagram."""


class GatewayAuthError(GatewayError):
    """Indica falha na autenticação ou na validação da sessão."""


class TwoFactorRequiredError(GatewayAuthError):
    """Indica que o Instagram exige o segundo fator de autenticação."""


class ChallengeRequiredError(GatewayAuthError):
    """Indica que o Instagram exige confirmação de segurança."""


class RateLimitError(GatewayError):
    """Indica que o Instagram limitou ou bloqueou a requisição."""

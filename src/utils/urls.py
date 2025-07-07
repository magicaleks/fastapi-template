from src.core.config import config
from src.models.confirmations import ConfirmationModel


def gen_confirm_url(confirm: ConfirmationModel) -> str:
    return f"{config().MAIN_DOMAIN}/auth/confirmation/{str(confirm.confirmation_type)}/{str(confirm.token)}"

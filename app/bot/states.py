from aiogram.fsm.state import State, StatesGroup


class DealWizard(StatesGroup):
    role = State()
    gift_link = State()
    method = State()
    amount = State()
    confirm = State()


class WalletStates(StatesGroup):
    address = State()


class RequisiteStates(StatesGroup):
    v1 = State()
    v2 = State()


class AdminStates(StatesGroup):
    guarantor_v1 = State()
    guarantor_v2 = State()
    deal_lookup = State()

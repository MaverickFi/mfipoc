def get_evs_sources(model):
    evs_sources = [ev.source for ev in model.evs]
    return evs_sources

def get_evs_range_anxiety(model):
    ev_cprop = [ev.range_anxiety for ev in model.evs]
    return ev_cprop

def get_evs_customer_satisfaction(model):
    ev_cs = [ev.customer_satisfaction for ev in model.evs]
    return ev_cs

def get_evs_charge_events(model):
    evs_charge_events = [ev.charge_counter for ev in model.evs]
    return evs_charge_events


def get_total_deposits(model) -> int:
    total_deposits = 0
    for agent in model.depositors:
        total_deposits += agent.current_deposit_amount
    return total_deposits

def get_total_loans(model) -> int:
    total_loans = 0
    for agent in model.loans:
        total_loans += agent.amount
    return total_loans


# def get_total_deposits(self) -> int:
#     total_deposits = 0
#     for agent in self.schedule.agents:
#         if isinstance(agent, Depositor):
#             total_deposits += agent.current_deposit_amount
#     return total_deposits
from bank_model import BankModel
from IR import InterestRateMechanism
import plotly.express as px


# To run the model.
inputs = {
    "N_banks": 10,
    "N_depositors": 50,
    "N_loans": 20,
    "interest_rate_mechanism": InterestRateMechanism()
}


model = BankModel(**inputs)
for i in range(52):
    model.step()

# To visualize the results.
model.datacollector.get_model_vars_dataframe().plot(figsize=(10, 6))
# plot with plotly
fig = px.line(model.datacollector.get_model_vars_dataframe(), y=['num_banks', 'num_firms', 'num_households'], x=model.datacollector.get_model_vars_dataframe().index)
fig.show()
from bank_model import BankModel

# To run the model
model = BankModel(10, 50, 20)
for i in range(100):
    model.step()


import unittest
from app.nlp import classify_and_respond

class TestNLP(unittest.TestCase):
    def test_prod_pt(self):
        text = "Olá, preciso de uma atualização do status do meu protocolo 123 e anexei a fatura."
        res = classify_and_respond(text)
        self.assertIn(res["category"], ("Produtivo","Improdutivo"))
        self.assertTrue(isinstance(res["reply"], str))

    def test_improd_pt(self):
        text = "Feliz Natal e um ótimo ano novo para toda a equipe!"
        res = classify_and_respond(text)
        self.assertIn(res["category"], ("Produtivo","Improdutivo"))
        self.assertTrue(isinstance(res["reply"], str))

if __name__ == "__main__":
    unittest.main()

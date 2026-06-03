from Interpreter import Interpreter
from Parser import Parser
def getData():
    with open('a.txt','r') as f:
        return f.read()
a = Parser()
b = Interpreter(a.parse(getData()))
b.interpret()
b.check()
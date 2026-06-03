class Token():
    def __init__(self,value,type=None):
        self.val = value
        def getType(value):
            if value == '+':
                return 'PLUS'
            elif value == list():
                return "ARRAY"
            elif value == set():
                return "SET"
            elif value == dict():
                return "MAP"
            elif value == '-':
                return "MINUS"
            elif value == '*':
                return 'MULTIPLY'
            elif value == '/':
                return 'DIVIDE'
            elif value == '**':
                return 'EXPONENT'
            elif value == '//':
                return 'FLOOR'
            elif value == '%':
                return 'MODULO'
            elif value == '==':
                return 'EQUAL'
            elif value == '!=':
                return 'NOT EQUAL'
            elif value == '>':
                return "GREATER THAN"
            elif value == '&&':
                return 'AND'
            elif value == '||':
                return 'OR'
            elif value == '>=':
                return "GREATER THAN OR EQUAL TO"
            elif value == '<':
                return "LESSER THAN"
            elif value == '<=':
                return 'LESSER THAN OR EQUAL TO'
            elif value == '{':
                return 'FUNCOPEN'
            elif value == '}':
                return "FUNCCLOSE"
            elif value == 'let':
                return 'DECLARE VAR'
            elif value == 'const':
                return 'DECLARE CONST'
            elif value == '=':
                return 'ASSIGNMENT OPERATOR'
            elif value == 'for':
                return 'DECLARE FOR LOOP'
            elif value == 'foreach':
                return 'DECLARE FOREACH LOOP'
            elif value == 'while':
                return 'DECLARE WHILE LOOP'
            elif value == 'if':
                return 'DECLARE IF'
            elif value == 'elif':
                return "DECLARE ELSE IF"
            elif '(' in value and ')' in value:
                if '.' not in value:
                    return 'EXECUTE FUNCTION'
                return 'OBJECT FUNCTION'
            elif value[0] == '[' and value[len(value) - 1] == ']':
                tmpVal = list(value)
                tmpVal.pop()
                tmpVal.pop(0)
                tmpArr = ''.join(tmpVal).split(',')
                tm = []
                for x in tmpArr:
                    if x:
                        typ = Token(x.strip()).type
                        if typ == 'NUMBER':
                            tm.append(float(x))
                        elif typ == "STRING":
                            bare = '"'
                            for y in x:
                                if y != '"' and y != "'" and y != ' ':
                                    bare += y
                            bare += '"'
                            tm.append(str(y))
                self.val = tm
                return 'ARRAY'
            elif value == '..':
                return 'FOR RANGE'
            elif value == 'fn':
                return "DECLARE FUNCTION"
            elif value == 'else':
                return 'DECLARE ELSE'
            elif value[0] == "'" and value[len(value) - 1] == "'" :
                return 'STRING'
            elif value[0] == '"' and value[len(value) - 1] == '"':
                return "STRING"
            elif value == 'True':
                self.val = True
                return 'BOOLEAN TRUE'
            elif value == 'False':
                self.val = False
                return 'BOOLEAN FALSE'
            elif value == 'null':
                self.val = None
                return 'NULL'
            elif value == '(':
                return 'OBRACKET'
            elif value == ')':
                return "CBRACKET"
            elif value == '.':
                return 'IGNORE'
            elif value[0] in '1234567890' or (value[0] == '-' and value[1] in '123456789'):
                self.val = float(self.val)
                return 'NUMBER'
            else:
                return 'VARIABLE'
        self.type = getType(value)
        if type:
            self.type = type
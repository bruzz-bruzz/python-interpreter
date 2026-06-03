from Token import Token
class Parser():
    def __init__(self):
        self.data = []
    def parse(self,string):
        arr = string.split('\n')
        res = []
        while arr:
            p = arr.pop(0).split(' ')
            stk = p.pop(0)
            tmp = []
            while p:
                p2 = p.pop(0)
                if p2 and stk:
                    if Token(p2).type != Token(stk).type:
                        prev = Token(stk)
                        tmp.append(Token(stk))
                        stk = p2
                    else:
                        if Token(p2).type == 'CBRACKET' or Token(p2).type == "OBRACKET":
                            tmp.append(Token(stk))
                            stk = p2
                        else:
                            stk += p2
                else:
                    stk = p2
            if stk:
                tmp.append(Token(stk))
            res.append(tmp)
        return res
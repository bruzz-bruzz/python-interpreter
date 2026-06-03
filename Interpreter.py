from Token import Token
from Functions import *
import time
class Interpreter():
    def __init__(self,code):
        self.code = code
        self.vars = {}
        self.consts = {}
        self.functions = {}
        self.functionParams = {}
    def getVarValue(self,s):
        if s in self.vars.keys():
            return self.vars[s]
        if s in self.consts.keys():
            return self.consts[s]
    def runObjectFunction(self,s):
        left = 0
        while left < len(s.val):
            if s.val[left] == '.':
                break
            left += 1
        objName = s.val[:left]
        objName = self.getVarValue(objName)
        objType = objName.type
        right = left + 1
        while right < len(s.val):
            if s.val[right] == '(':
                break
            right += 1
        funcName = s.val[left+1:right]
        params = s.val[right+1:len(s.val) - 1].split(',')
        for x in range(len(params)):
            params[x] = Token(params[x])
        for x in range(len(params)):
            if params[x].type == 'VARIABLE':
                params[x] = self.getVarValue(params[x].val)
        returnFunction = runFunction(funcName,params,object=objName,objType=objType)
        return returnFunction
    def executeFunction(self,s):
        l,r = 0,len(s.val) - 1
        while l < len(s.val):
            if s.val[l] == '(':
                break
            l += 1
        ob,cb = 1,0
        r = l + 1
        while True:
            if s.val[r] == '(':
                ob += 1
            if s.val[r] == ')':
                cb += 1
            if ob == cb:
                break
            r += 1
        funcName = s.val[:l]
        params = s.val[l+1:r].split(',')
        if funcName not in BUILT_IN_FUNCTIONS:
            d = {}
            for x in self.functionParams[funcName]:
                if x:
                    tmp = Token(params.pop(0))
                    if tmp.type == "VARIABLE":
                        tmp = self.getVarValue(tmp.val)
                    d[x] = tmp
            self.interpret([c[:] for c in self.functions[funcName]],tempVars = d,scoped=True)
        else:
            par2 = []
            for x in range(len(params)):
                params[x] = Token(params[x])
            for x in params:
                if x.type == 'VARIABLE':
                    par2.append(self.getVarValue(x.val))
                else:
                    par2.append(x)
            functionReturn = runFunction(funcName,par2)
            return functionReturn
    def parseIf(self,arr):
        conditions,codes = [],[]
        while arr:
            p = arr.pop(0)
            if p[0].type != 'DECLARE ELSE':
                p.pop(0)
                tmp = []
                while p:
                    tmp.append(p.pop(0))
                if tmp[len(tmp) - 1].type == 'FUNCOPEN':
                    tmp.pop()
                conditions.append(tmp)
                tmp = []
                ob,cb = 1,0
                while arr:
                    p2 = arr.pop(0)
                    for x in p2:
                        if x.type == 'FUNCOPEN':
                            ob += 1
                        if x.type == 'FUNCCLOSE':
                            cb += 1
                    if ob == cb:
                        break
                    else:
                        tmp.append(p2)
                codes.append(tmp)
            elif p[0].type == 'DECLARE ELSE':
                tmp = []
                ob,cb = 1,0
                while arr:  
                    p2 = arr.pop(0)
                    for x in p2:
                        if x.type == 'FUNCOPEN':
                            ob += 1
                        if x.type == "FUNCCLOSE":
                            cb += 1
                    if ob == cb:
                        break
                    else:
                        tmp.append(p2)
                codes.append(tmp)
        return conditions,codes
    def interpret(self,arr = None,tempVars = None, scoped = False):
        array = self.code
        toBeDeleted = []
        if tempVars != None:
            for x in tempVars.keys():
                tmp = tempVars[x]
                if tmp.type == 'VARIABLE':
                    tmp = self.getVarValue(tmp.val)
                self.vars[x] = tmp
                toBeDeleted.append(x)
        if arr:
            array = arr[:]
        while array:
            p = array.pop(0)
            stk = []
            while p:
                p2 = p.pop(0)
                if p2.type == 'VARIABLE' and len(p) > 0 and p[0].type == 'ASSIGNMENT OPERATOR' and p2.val not in self.consts.keys():
                    p.pop(0)
                    tmp = []
                    while p:
                        tmp.append(p.pop(0))
                    while len(tmp) > 1 or tmp[0].type == 'EXECUTE FUNCTION' or tmp[0].type == 'OBJECT FUNCTION':
                        tmp = [self.interpret([tmp])]
                    tmp = tmp.pop()
                    if tmp.type == 'VARIABLE':
                        tmp = self.getVarValue(tmp.val)
                    self.vars[p2.val] = tmp
                elif p2.type == 'OBRACKET':
                    tmp = []
                    ob,cb = 1,0
                    while p:
                        p3 = p.pop(0)
                        if p3.type == 'OBRACKET':
                            ob += 1
                        elif p3.type == 'CBRACKET':
                            cb += 1
                        if ob == cb:
                            break
                        else:
                            tmp.append(p3)
                    while len(tmp) > 1:
                        tmp = [self.interpret([tmp])]
                    stk.append(tmp.pop(0))
                elif p2.type == 'DECLARE CONST':
                    constName = p.pop(0)
                    p.pop(0)
                    tmp = []
                    while p:
                        tmp.append(p.pop(0))
                    while len(tmp) > 1 or tmp[0].type == 'EXECUTE FUNCTION' :
                        tmp = [self.interpret([tmp])]
                    if tmp[0].type == 'VARIABLE':
                        tmp[0] = self.getVarValue(tmp[0].val)
                    elif tmp[0].type == 'OBJECT FUNCTION':
                        tmp[0] = self.runObjectFunction(tmp[0])
                    tmp = tmp.pop()
                    if tmp.type == 'VARIABLE':
                        tmp = self.getVarValue(tmp.val)
                    self.consts[constName.val] = tmp
                    if scoped:
                        toBeDeleted.append(constName.val)
                elif p2.type == 'DECLARE VAR':
                    varName = p.pop(0)
                    p.pop(0)
                    tmp = []
                    while p:
                        tmp.append(p.pop(0))
                    while len(tmp) > 1 or tmp[0].type == "EXECUTE FUNCTION":
                        tmp = [self.interpret([tmp])]
                    if tmp[0].type == 'VARIABLE':
                        tmp[0] = self.getVarValue(tmp[0].val)
                    elif tmp[0].type == 'OBJECT FUNCTION':
                        tmp[0] = self.runObjectFunction(tmp[0])
                    tmp = tmp.pop()
                    if tmp.type == 'VARIABLE':
                        tmp = self.getVarValue(tmp.val)
                    self.vars[varName.val] = tmp
                    if scoped:
                        toBeDeleted.append(varName.val)
                elif p2.type == 'PLUS':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) + float(next.val)))
                        stk.append(ret)
                    elif prev.type == 'STRING' and next.type == 'STRING':
                        ret = Token(str(prev.val[:len(prev.val) - 1] + next.val[1:]))
                        stk.append(ret)
                elif p2.type == 'MINUS':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) - float(next.val)))
                        stk.append(ret)
                elif p2.type == 'MULTIPLY':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) * float(next.val)))
                        stk.append(ret)
                elif p2.type == 'DIVIDE':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) / float(next.val)))
                        stk.append(ret)
                elif p2.type == 'EXPONENT':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) ** float(next.val)))
                        stk.append(ret)
                elif p2.type == 'FLOOR':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) // float(next.val)))
                        stk.append(ret)
                elif p2.type == 'MODULO':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) % float(next.val)))
                        stk.append(ret)
                elif p2.type == 'EQUAL':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    ret = Token(str(next.val == prev.val))
                    stk.append(ret)
                elif p2.type == 'NOT EQUAL':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    ret = Token(str(prev.val != next.val))
                    stk.append(ret)
                elif p2.type == 'GREATER THAN':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) > float(next.val)))
                        stk.append(ret)
                elif p2.type == 'GREATER THAN OR EQUAL TO':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) >= float(next.val)))
                        stk.append(ret)
                elif p2.type == 'LESSER THAN':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) < float(next.val)))
                        stk.append(ret)
                elif p2.type == 'LESSER THAN OR EQUAL TO':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    if prev.type == 'NUMBER' and next.type == 'NUMBER':
                        ret = Token(str(float(prev.val) <= float(next.val)))
                        stk.append(ret)
                elif p2.type == 'AND':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    ret = Token(str(bool(prev.val) and bool(next.val)))
                    stk.append(ret)
                elif p2.type == 'OR':
                    spop = stk.pop()
                    if spop.type == 'VARIABLE':
                        prev = self.getVarValue(spop.val)
                    else:
                        prev = spop
                    npop = []
                    while p:
                        npop.append(p.pop(0))
                    while len(npop) > 1:
                        npop = [self.interpret([npop])]
                    npop = npop.pop(0)
                    if npop.type == 'VARIABLE':
                        next = self.getVarValue(npop.val)
                    else:
                        next = npop
                    ret = Token(str(bool(prev.val) or bool(next.val)))
                    stk.append(ret)
                elif p2.type == 'EXECUTE FUNCTION':
                    ret = self.executeFunction(p2)
                    if ret:
                        stk.append(ret)
                elif p2.type == 'DECLARE FUNCTION':
                    funcName = p.pop(0)
                    l,r = 0,len(funcName.val) - 1
                    while True:
                        if funcName.val[l] == '(' and funcName.val[r] == ')':
                            break
                        else:
                            if funcName.val[l] != '(':
                                l += 1
                            if funcName.val[r] != ')':
                                r -= 1
                    params = funcName.val[l+1:r].split(',')
                    code = []
                    ob,cb = 1,0
                    while array:
                        p3 = array.pop(0)
                        for x in p3:
                            if x.type == 'FUNCOPEN':
                                ob += 1
                            if x.type == 'FUNCCLOSE':
                                cb += 1
                        if cb == ob:
                            break
                        else:
                            code.append(p3)
                    self.functions[funcName.val[:l]] = code
                    self.functionParams[funcName.val[:l]] = params
                elif p2.type == 'DECLARE IF':
                    tmp = [[Token('if')]]
                    while p:
                        tmp[0].append(p.pop(0))
                    while array:
                        b = False
                        p3 = array.pop(0)
                        for x in p3:
                            if x.type == 'DECLARE ELSE':
                                b = True
                        if b:
                            break
                        else:
                            tmp.append(p3)
                    ob,cb = 1,0
                    tmp.append([Token('else'),Token('{')])
                    while array:
                        p3 = array.pop(0)
                        for x in p3:
                            if x.type == 'FUNCOPEN':
                                ob += 1
                            if x.type == "FUNCCLOSE":
                                cb += 1
                        if ob == cb:
                            tmp.append(p3)
                            break
                        else:
                            tmp.append(p3)
                    conditions,codes = self.parseIf([c[:] for c in tmp])
                    left = 0 
                    executed = False
                    while left < len(conditions):
                        result = self.interpret([conditions[left]])
                        if result and result.type == "BOOLEAN TRUE":
                            self.interpret([c[:] for c in codes[left]],scoped=True)
                            executed = True
                            break
                        left += 1
                    if executed == False:
                        self.interpret([c[:] for c in codes[len(codes) - 1]],scoped=True)
                elif p2.type == 'DECLARE FOR LOOP':
                    trackVar = p.pop(0)
                    left,right = [],[]
                    while p:
                        p3 = p.pop(0)
                        if p3.type == 'FOR RANGE':
                            break
                        left.append(p3)
                    while p:
                        right.append(p.pop(0))
                    if right[len(right) - 1].type == 'FUNCOPEN':
                        right.pop()
                    while len(left) > 1:
                        left = [self.interpret([left])]
                    while len(right) > 1:
                        right = [self.interpret([right])]
                    code = []
                    ob,cb = 1,0
                    while array:
                        curBlock = array.pop(0)
                        for x in curBlock:
                            if x.type == 'FUNCOPEN':
                                ob += 1
                            if x.type == 'FUNCCLOSE':
                                cb += 1
                        if ob == cb:
                            break
                        else:
                            code.append(curBlock)
                    if left[0].type == 'VARIABLE':
                        left[0] = self.getVarValue(left[0].val)
                    if right[0].type == 'VARIABLE':
                        right[0] = self.getVarValue(right[0].val)
                    start_val = int(left.pop().val)
                    end_val = int(right.pop().val)
                    for x in range(start_val, end_val + 1):
                        tmpDict = {trackVar.val:Token(str(x))}
                        self.interpret([c[:] for c in code],tempVars=tmpDict,scoped=True)
                elif p2.type == 'DECLARE WHILE LOOP':
                    tmp = []
                    while p:
                        tmp.append(p.pop(0))
                    code = []
                    ob,cb = 1,0
                    while array:
                        p3 = array.pop(0)
                        for x in p3:
                            if x.type == 'FUNCCLOSE':
                                cb += 1
                            elif x.type == 'FUNCOPEN':
                                ob += 1
                        if cb == ob:
                            break
                        else:
                            code.append(p3)
                    if tmp[len(tmp) - 1].type == 'FUNCOPEN':
                        tmp.pop()
                    while self.interpret([tmp[:]]).val == True:
                        self.interpret([d[:] for d in code],scoped=True)
                elif p2.type == 'OBJECT FUNCTION':
                    ret = self.runObjectFunction(p2)
                    if ret:
                        stk.append(ret)
                elif p2.type == 'DECLARE FOREACH LOOP':
                    trackVar = p.pop(0)
                    p.pop(0)
                    trackingObj = p.pop(0)
                    if trackingObj.type == 'VARIABLE':
                        trackingObj = self.getVarValue(trackingObj.val)
                    code = []
                    ob,cb = 1,0
                    while array:
                        cur = array.pop(0)
                        for x in cur:
                            if x.type == 'FUNCOPEN':
                                ob += 1
                            if x.type == 'FUNCCLOSE':
                                cb += 1
                        if ob == cb:
                            break
                        else:
                            code.append(cur)
                    for x in trackingObj.val:
                        self.interpret([c[:] for c in code], tempVars = {trackVar.val:Token(str(x))},scoped=True)
                else:
                    if p2.type == 'VARIABLE':
                        p2 = self.getVarValue(p2.val)
                    elif p2.type == 'OBJECT FUNCTION':
                        p2 = self.runObjectFunction(p2)
                    stk.append(p2)
        if toBeDeleted:
            for x in toBeDeleted:
                if x in self.vars.keys():
                    del self.vars[x]
            toBeDeleted = []
        if arr:
            if stk:
                return stk.pop()
    def check(self):
        pass
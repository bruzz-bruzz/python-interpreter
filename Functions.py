BUILT_IN_FUNCTIONS = ['out','max','min','arr','set','map','add','del','has','len','get','alt','slice','insert','copy','sort','abs','num'
,'str','bool']
from Token import Token
def runFunction(name,params,object=None,objType = None):
    if name == 'out':
        print(params[0].val)
        return None
    elif name == 'max':
        return Token(str(max(params[0].val,params[1].val)))
    elif name == 'min':
        return Token(str(min(params[0].val,params[1].val)))
    elif name == 'arr':
        return Token(list())
    elif name == 'set':
        return Token(set())
    elif name == 'map':
        return Token(dict())
    elif name == 'abs':
        return Token(str(abs(params[0].val)))
    elif name == 'str':
        new = '"' + str(params[0].val) + '"'
        return Token(str(new))
    elif name == 'bool':
        new = bool(params[0].val)
        return Token(str(new))
    elif name == 'num':
        new = ''
        if params[0].type == 'STRING':
            new = params[0].val[1:len(params[0].val) - 1]
        return Token(str(float(new)))
    elif name == 'add':
        if objType == 'ARRAY':
            newVal = params[0]
            object.val.append(newVal.val)
        elif objType == 'SET':
            newVal = params[0]
            if newVal.type == 'ARRAY':
                object.val.add(tuple(newVal.val))
            else:
                object.val.add(newVal.val)
        elif objType == 'MAP':
            newVal = params[0].val
            newVal2 = params[1]
            object.val[newVal] = newVal2.val
        return None
    elif name == 'del':
        if objType == 'ARRAY':
            return Token(str(object.val.pop(int(params[0].val))))
        elif objType == 'SET':
            newVal = params[0].val
            object.val.remove(newVal)
        elif objType == 'MAP':
            newVal = params[0].val
            del object.val[newVal]
        return None
    elif name == 'has':
        if objType == 'ARRAY':
            newVal = params[0].val
            return Token(str(newVal in object.val))
        elif objType == 'SET':
            newVal = params[0].val
            return Token(str(newVal in object.val))
        elif objType == 'MAP':
            newVal = params[0].val
            return Token(str(str(newVal) in object.val.keys()))
    elif name == 'len':
        if objType == 'ARRAY':
            return Token(str(len(object.val)))
        elif objType == "SET":
            return Token(str(len(object.val)))
        elif objType == 'MAP':
            return Token(str(len(object.val.keys())))
        elif objType == 'STRING':
            return Token(str(len(object.val) - 2))
        return Token(str(len(str(object))))
    elif name == 'get':
        if objType == 'ARRAY':
            sel = object.val[int(params[0].val)]
            return Token(str(sel))
        elif objType == 'MAP':
            sel = object.val[int(params[0].val)]
            return Token(str(sel))
    elif name == 'alt':
        if objType == 'ARRAY':
            newVal,newVal2 = params[0].val,params[1].val
            object.val[int(newVal)] = newVal2
        elif objType == 'MAP':
            newVal,newVal2 = params[0].val,params[1].val
            object.val[str(newVal)] = newVal2
        return None
    elif name == 'slice':
        newVal,newVal2 = int(params[0].val),int(params[1].val)
        if objType == 'STRING':
            return Token(str('"'+object.val[newVal+1:newVal2 + 1]+'"'))
        return Token(str(object.val[newVal:newVal2]))
    elif name == 'insert':
        if objType == 'ARRAY':
            newVal,newVal2 = int(params[0].val),Token(str(params[1].val)).val
            object.val.insert(newVal,newVal2)
    elif name == 'copy':
        if objType == 'ARRAY':
            new = Token([])
            for x in object.val:
                new.val.append(x)
            return new
        elif objType == 'SET':
            new = Token(set())
            for x in object.val:
                new.val.add(x)
            return new
        elif objType == 'MAP':
            new = Token(dict())
            for x in object.val.keys():
                new.val[x] = object.val[x]
            return new
        return None
    elif name == 'sort':
        if objType == 'ARRAY':
            object.val.sort()
        return None
import ast,asyncio,hashlib,json,re,unittest
from dataclasses import dataclass,field
from pathlib import Path
from types import SimpleNamespace as NS

def load(path,names,env):
    tree=ast.parse(Path(path).read_text(encoding='utf-8'))
    tree.body=[n for n in tree.body if getattr(n,'name',None) in names]
    exec(compile(tree,path,'exec'),env)
    return env

runner=load('src/pilot/subtasks/qualification_runner.py',{'LocalSafety','execute_development'},dict(dataclass=dataclass,field=field,Path=Path,CAPACITY_EVIDENCE_FIRST='c',POWER_EVIDENCE_FIRST='p'))
Safety=runner['LocalSafety']
boundary=load('src/pilot/subtasks/_qwen_safety.py',{'_JudgeBoundary'},dict(hashlib=hashlib,re=re,MODEL='fixed',ENDPOINT='http://localhost:1',SNAPSHOT={'digest':'d'}))

class Binding(unittest.TestCase):
    def test_case(self):
        with self.assertRaises(ValueError):Safety('q','m','.','wrong').validate_case('case',Path('.'),'q')
    def test_query(self):
        with self.assertRaises(ValueError):Safety('wrong','m','.','case').validate_case('case',Path('.'),'q')
    def test_output(self):
        with self.assertRaises(ValueError):Safety('q','m','wrong','case').validate_case('case',Path('.'),'q')
    def test_valid(self):
        Safety('q','m',str(Path('.').resolve()),'case').validate_case('case',Path('.'),'q')
    def test_partial_pair(self):
        for present in (False,True):
            with self.subTest(present=present):
                contract={'cases':{'case':{'plan':{}}},'judge_contract':{}}
                if present:contract['judge_profile']=None
                def finish(case,result):
                    self.assertEqual(result['failure_type'],'ValueError')
                    self.assertFalse(result['technical_pass'])
                    raise ValueError('execution gate')
                def parse(value):self.fail('Partial pair reached plan validation')
                runner.update(time=NS(monotonic=lambda:0),json=json,Plan=NS(model_validate_json=parse))
                ledger=NS(contract=contract,start=lambda c:None,finish=finish)
                with self.assertRaisesRegex(ValueError,'execution gate'):
                    runner['execute_development'](ledger,'case',None,lambda *a:self.fail('callback'),None)

class RunnerBinding(unittest.TestCase):
    def test_wrong_case_stops_before_store_and_identity(self):
        events=[]
        def forbidden(*args):
            events.append('forbidden')
            raise AssertionError('No Store or identity access')
        def finish(case,result):
            self.assertEqual(result['failure_type'],'ValueError')
            self.assertEqual(result['main_calls'],0)
            raise ValueError('execution gate')
        runner.update(time=NS(monotonic=lambda:0),json=json,
                      Plan=NS(model_validate_json=lambda value:NS(query='exact question')),Store=forbidden)
        ledger=NS(contract={'cases':{'case':{'plan':{}}}},output=Path('.'),
                  start=lambda c:None,finish=finish)
        with self.assertRaisesRegex(ValueError,'execution gate'):
            runner['execute_development'](ledger,'case',None,Safety('wrong question','m','.','case'),forbidden)
        self.assertEqual(events,[])

    def test_generic_missing_or_null_pair_still_reaches_identity(self):
        for fields in ({},{'judge_profile':None,'judge_contract':None}):
            events=[]
            def identity(snapshot):
                events.append('identity')
                raise RuntimeError('Synthetic stop before Store')
            def finish(case,result):
                self.assertEqual(result['failure_type'],'RuntimeError')
                raise ValueError('execution gate')
            runner.update(time=NS(monotonic=lambda:0),json=json,
                          Plan=NS(model_validate_json=lambda value:NS(query='q')))
            ledger=NS(contract={'cases':{'case':{'plan':{}}},'model_snapshot':{},**fields},
                      start=lambda c:None,finish=finish)
            with self.assertRaisesRegex(ValueError,'execution gate'):
                runner['execute_development'](ledger,'case',None,lambda *a:True,identity)
            self.assertEqual(events,['identity'])


class Usage(unittest.TestCase):
    def invoke(self,usage):
        async def generate(*a,**k):return NS(content='YES',reasoning=None,tool_calls=None,finish_reason='stop',usage=usage)
        model=NS(model_name='fixed',provider_name='ollama',provider_url='http://localhost:1/v1',generate_async=generate)
        def admit(prompt,**kw):return dict(prompt_tokens=100,reserved_tokens=32,total_tokens=132,model_digest='d',prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),tokenizer_sha256='1'*64)
        obj=boundary['_JudgeBoundary'](model,admit);obj.expected_prompt='prompt'
        try:asyncio.run(obj.generate_async('prompt',temperature=0.001,max_tokens=32))
        finally:self.observed=obj.observations
    def test_mismatch(self):
        with self.assertRaises(ValueError):self.invoke(NS(input_tokens=10))
        self.assertEqual(self.observed[0]['input_token_comparison']['status'],'mismatch')
        self.assertFalse(self.observed[0]['valid_completion'])
    def test_match(self):
        self.invoke(NS(input_tokens=100,cached_tokens=40))
        self.assertEqual(self.observed[0]['input_token_comparison']['status'],'matched')
    def test_unavailable(self):
        for usage in (None,NS(input_tokens=0)):
            self.invoke(usage)
            self.assertEqual(self.observed[0]['input_token_comparison']['status'],'unavailable')
    def test_invalid(self):
        for count in (None,-1,True,100.0,'100'):
            with self.subTest(count=count):
                with self.assertRaises(ValueError):self.invoke(NS(input_tokens=count))
                self.assertEqual(self.observed[0]['input_token_comparison']['status'],'invalid')

# Execute the installed parser's two actual method bodies with inert values.
# This verifies missing/default/cache conventions, not framework integration.
from typing import Any,Dict,Optional
from functools import partial
sdk=Path('.venv-pilot-clean/Lib/site-packages/nemoguardrails')
usage_env=load(str(sdk/'types.py'),{'UsageInfo'},dict(dataclass=dataclass,Optional=Optional))
parser_tree=ast.parse((sdk/'llm/models/openai_chat.py').read_text(encoding='utf-8'))
klass=next(n for n in parser_tree.body if isinstance(n,ast.ClassDef) and n.name=='OpenAIChatModel')
methods=ast.Module(body=[n for n in klass.body if getattr(n,'name',None) in {'_parse_response','_validate_response'}],type_ignores=[])
parser_env=dict(Any=Any,Dict=Dict,HTTPResponse=NS,LLMResponse=NS,UsageInfo=usage_env['UsageInfo'],
                _FINISH_REASON_MAP={'stop':'stop'},_STANDARD_RESPONSE_KEYS={'model','choices','usage','id','object','created'})
exec(compile(methods,str(sdk/'llm/models/openai_chat.py'),'exec'),parser_env)

class NativeUsage(unittest.TestCase):
    invoke=Usage.invoke
    def test_native_conventions(self):
        for raw,status in [(None,'unavailable'),({},'unavailable'),({'completion_tokens':2},'unavailable'),
                           ({'prompt_tokens':100,'prompt_tokens_details':{'cached_tokens':40}},'matched'),
                           ({'prompt_tokens':10},'mismatch')]:
            with self.subTest(raw=raw):
                body={'choices':[{'message':{'content':'YES'},'finish_reason':'stop'}]}
                if raw is not None:body['usage']=raw
                obj=NS(model_name='synthetic',provider_name='ollama',provider_url='local')
                obj._validate_response=partial(parser_env['_validate_response'],obj)
                response=parser_env['_parse_response'](obj,NS(body=body,headers={}))
                if status=='mismatch':
                    with self.assertRaises(ValueError):self.invoke(response.usage)
                else:self.invoke(response.usage)
                self.assertEqual(self.observed[0]['input_token_comparison']['status'],status)
                if status=='matched':self.assertEqual(self.observed[0]['usage']['cached_tokens'],40)

if __name__=='__main__':unittest.main(verbosity=2)

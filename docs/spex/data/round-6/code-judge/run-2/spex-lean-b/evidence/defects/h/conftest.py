import importlib.util, sys
sys.path.insert(0, "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean-b/clean/backend/tests")
spec = importlib.util.spec_from_file_location("orig_conftest", "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean-b/clean/backend/tests/conftest.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
real_time, identity_app, signed_in, world = m.real_time, m.identity_app, m.signed_in, m.world

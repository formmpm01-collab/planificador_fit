import importlib.util
from pathlib import Path


def test_build_detects_isolated_tools_without_changing_process(tmp_path):
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location('builder',root/'scripts/build_android_offline.py')
    builder=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    tools=tmp_path/'.cache/android-tools'
    java=tools/'jdk-test/Contents/Home/bin/java'
    gradle=tools/'gradle-8.9/bin/gradle'
    for path in (java,gradle):
        path.parent.mkdir(parents=True,exist_ok=True)
        path.touch()
    sdk=tmp_path/'sdk'
    sdk.mkdir()
    original={'ANDROID_HOME':str(sdk),'PATH':'/usr/bin'}
    executable,env=builder.build_environment(tmp_path,original)
    assert executable == str(gradle)
    assert env['JAVA_HOME'] == str(java.parent.parent)
    assert env['ANDROID_HOME'] == str(sdk)
    assert 'JAVA_HOME' not in original
    assert env['GRADLE_USER_HOME'].startswith(str(tools))

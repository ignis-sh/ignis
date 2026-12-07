{pythonPackages}:
pythonPackages.buildPythonPackage {
  pname = "ignis-core";
  version = "0.1.0";

  src = ./.;

  pyproject = true;

  build-system = [pythonPackages.setuptools];

  pythonImportsCheck = ["ignis_core"];
}

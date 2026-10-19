import sys
import os
import site


def get_environment_name() -> str:
    return os.path.basename(os.path.normpath(sys.prefix))


if sys.prefix == sys.base_prefix:
    print("\nMATRIX STATUS: You're still plugged in\n")
    print(f"Current Python: {sys.executable}")
    print("Virtual Environment: None detected\n")
    print("WARNING: You're still in the global environment!")
    print("The machines can see everything you install.\n")
    print("To enter the construct, run:")
    print("python -m venv (name) #create venv")
    print("\nAnd activate: ")
    print("source (name)/bin/activate # On Unix")
    print("(name) \\Scripts\\activate #on Windows\n")
    print("Then run again the construct.py program")
else:
    print("MATRIX STATUS: Welcome to the construct\n")
    print(f"Current Python: {sys.executable}")
    print(f"Virtual Environment: {get_environment_name()}")
    print(f"Environment Path: {sys.prefix}\n")
    print("SUCCESS: You're in an isolated environment!\n"
          "Safe to install packages without affecting\n"
          "the global system.\n")
    print("Package installation path:")
    package_path = site.getsitepackages()
    print(package_path[0])

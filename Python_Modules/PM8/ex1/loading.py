import importlib
import sys


def check_package(package_name: str, purpose: str) -> bool:
    try:
        module = importlib.import_module(package_name)
        version = getattr(module, "__version__", "unknown")
        print(f"[OK] {package_name} ({version}) - {purpose}")
        return True
    except ModuleNotFoundError:
        print(f"[MISSING] {package_name} - {purpose}")
        return False


def print_dependency_management_comparison() -> None:
    print("\nDependency management comparison:")
    print("pip:")
    print("- Uses requirements.txt")
    print("- Installs packages into the current active environment")
    print("Poetry:")
    print("- Uses pyproject.toml")
    print("- Manages project metadata and dependencies together")
    print("- Can create and manage a dedicated virtual environment")


def main() -> None:
    print("LOADING STATUS: Loading programs...")
    print("Checking dependencies:")

    pandas_ok = check_package("pandas", "Data manipulation ready")
    numpy_ok = check_package("numpy", "Numerical computation ready")
    matplotlib_ok = check_package("matplotlib", "Visualization ready")

    if not pandas_ok or not numpy_ok or not matplotlib_ok:
        print("\nMissing dependencies detected")
        print("Install them with pip:")
        print("pip install -r requirements.txt")
        print("\nOr with Poetry:")
        print("poetry install")
        print("poetry run python loading.py")
        sys.exit(1)

    print_dependency_management_comparison()

    import numpy as np  # type: ignore[import-untyped]

    print("\nAnalyzing Matrix data...")
    matrix_data = np.random.randint(0, 100, 1000)
    print(f"Processing {len(matrix_data)} data points...")

    import pandas as pd  # type: ignore[import-untyped]

    dataframe = pd.DataFrame({"matrix_signal": matrix_data})
    average_signal = dataframe["matrix_signal"].mean()
    print(f"Average signal: {average_signal:.2f}")

    import matplotlib.pyplot as plt  # type: ignore[import-untyped]

    print("Generating visualization...")
    dataframe["matrix_signal"].plot(
        title="Matrix Signal Analysis",
        xlabel="Data point",
        ylabel="Signal strength",
    )
    plt.savefig("matrix_analysis.png")
    plt.close()

    print("Analysis complete!")
    print("Results saved to: matrix_analysis.png")


if __name__ == "__main__":
    main()

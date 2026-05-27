"""
Command line interface for CFA.
"""

import typer

app = typer.Typer(help="CFA — Capital Acceleration Framework")


@app.command()
def version():
    """Show version."""
    from cfa import __version__
    typer.echo(f"CFA version {__version__}")


@app.command()
def quickstart():
    """Run the synthetic quickstart example."""
    from examples.quickstart_synthetic import main as run
    run()


if __name__ == "__main__":
    app()

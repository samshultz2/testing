"""utils.latex_wrap.normalize edge cases."""


def test_array_table_inside_maths_is_kept_and_does_not_loop():
    """A table written as \\( \\begin{array} … \\hline … \\end{array} \\) is maths:
    normalize keeps it as typed (it used to recurse forever on it)."""
    from utils.latex_wrap import normalize
    t = ("[b]Table[/b]\n\n\\( \\begin{array}{|c|c|}\n\\hline\n\\textbf{S/N} & t\\,(\\text{min}) \\\\\n\\hline\n"
         "1 & 0.00 \\\\\n\\hline\n\\end{array} \\)\n\n[ul]\n[*]Tin C: \\( t_C = 11.00\\ \\text{minutes} \\)\n[/ul]")
    assert normalize(t) == t

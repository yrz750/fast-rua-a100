"""Draw the task-by-seed plot directly from the measured table."""
from pathlib import Path
from benchmark import read_runs, BUDGET, SEEDS


def render(runs):
    title = "LIBERO outcomes on A100"
    g = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 886 312" role="img">',
         f'<title>{title}</title>',
         '<desc>One pair of rows per suite. Every cell represents a completed episode.</desc>',
         '<rect width="886" height="312" rx="14" fill="#f2f6fa"/>',
         '<g font-family="Arial, sans-serif" fill="#142e46">']

    def label(x, y, content, size=15, weight=400, color="#142e46"):
        g.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{color}">{content}</text>')

    label(26, 37, title, 23, 700)
    label(26, 62, "Each column is a task within its suite. Top row = seed 0, bottom = seed 20.", 15)
    for x, name, color in ((638, "Success", "#15756e"), (750, "Failure", "#aa4628")):
        g.append(f'<rect x="{x}" y="23" width="15" height="15" rx="3" fill="{color}"/>')
        label(x+21, 36, name, 15, 600)
    for t in range(10):
        label(198 + t*53, 93, str(t), 14, 600, "#50647b")
    label(745, 93, "Successes", 14, 600, "#50647b")
    for i, suite in enumerate(BUDGET):
        y = 103 + i*50
        name = "LIBERO-10" if suite == "10" else suite.title()
        label(26, y+25, name, 17, 600)
        wins = 0
        for j, seed in enumerate(SEEDS):
            label(147, y+12+j*19, seed, 12, 400, "#50647b")
            for t in range(10):
                hit = runs[suite, t, seed][0]
                wins += hit
                x, top = 179+53*t, y+j*19
                color = "#15756e" if hit else "#aa4628"
                g.append(f'<rect x="{x}" y="{top}" width="46" height="16" rx="3" fill="{color}"/>')
                if not hit:
                    g.append(f'<path d="M{x+18} {top+8}h10" stroke="white" stroke-width="2"/>')
        label(756, y+25, f"{wins} / 20", 19, 700)
    return "\n".join(g + ["</g></svg>", ""])


if __name__ == "__main__":
    Path(__file__).with_name("libero.svg").write_bytes(render(read_runs()).encode("utf-8"))

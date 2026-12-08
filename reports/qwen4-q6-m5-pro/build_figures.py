"""Rebuild the bilingual PNG figures from the six published summary CSV files."""
import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
from matplotlib import font_manager, pyplot as plt

ROOT = Path(__file__).resolve().parent
INK, MUTED, GRID = '#122640', '#40556b', '#d8e2eb'
BLUE, TEAL, OCHRE = '#265da8', '#087d6d', '#a9601d'


def load(name):
    with (ROOT / 'data' / f'{name}.csv').open(encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def prepare(ax, axis='y'):
    ax.grid(axis=axis, color=GRID, linewidth=.8)
    ax.set_axisbelow(True)
    ax.spines[['top', 'left', 'right', 'bottom']].set_visible(False)
    ax.tick_params(length=0, pad=6, colors=MUTED)


def finish(fig, lang, name):
    out = ROOT / 'assets' / 'figures' / lang / f'{name}.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=145, facecolor='white')
    plt.close(fig)


def text_chart(lang, zh):
    labels = ['~1K', '~4K', '~8K', '~12K']
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.5), layout='constrained')
    fig.suptitle('文本生成 · 24 次配对请求' if zh else 'Text generation · 24 matched requests', fontweight='bold')
    for ax, field, title, ylabel in zip(
        axes, ('median_ttft_s', 'median_decode_tok_s'),
        ('首个 token 等待', '生成速度') if zh else ('Time to first token', 'Decode rate'),
        ('秒', 'token / 秒') if zh else ('seconds', 'tokens / second'),
    ):
        prepare(ax)
        ax.set_title(title, loc='left', fontweight='bold', pad=10)
        ax.set_ylabel(ylabel, color=MUTED)
        for profile, label, color in (('qwen4_q6','Qwen4 Q6',BLUE),('abl_6','Qwen3.8-27B-Q6',TEAL)):
            rows = [row for row in load('text-summary') if row['profile'] == profile]
            ax.plot(labels, [float(row[field]) for row in rows],
                    marker='o', linewidth=2.6, markersize=5, label=label, color=color)
        ax.set_ylim(bottom=0)
        ax.legend(loc='best', frameon=False)
    finish(fig, lang, '01-text')


def coding_chart(lang, zh):
    fig, ax = plt.subplots(figsize=(9.2, 4.4), layout='constrained')
    prepare(ax, 'x')
    ax.set_title('两道 Python 题 · 整题通过次数' if zh else 'Two Python tasks · full passes',
                 loc='left', fontweight='bold', pad=19)
    groups = [('abl_6_low', 'Qwen3.8-27B-Q6 low', TEAL), ('qwen4_q6_high', 'Qwen4 Q6 high', BLUE),
              ('abl_6_high', 'Qwen3.8-27B-Q6 high', OCHRE)]
    rows = load('coding-summary')
    counts = [sum(int(row['full_passes']) for row in rows if row['profile'] == key) for key, _, _ in groups]
    ax.barh([label for _,label,_ in groups], counts, color=[color for _,_,color in groups], height=.48)
    for index, count in enumerate(counts):
        ax.text(count + .22, index, f'{count}/9', va='center', color=INK, fontweight='bold')
    ax.invert_yaxis()
    ax.set_xlim(0,10.5)
    ax.set_xticks([0, 3, 6, 9])
    ax.set_xlabel('通过次数（每组重复生成 9 次）' if zh else 'Passes (9 generations per profile)', color=MUTED)
    finish(fig, lang, '02-coding')


def context_chart(lang, zh):
    runs = load('long-output')
    fig, ax = plt.subplots(figsize=(9.6, 4.8), layout='constrained')
    prepare(ax, 'x')
    ax.set_title('长输出 · 16,384 token 总上下文' if zh else 'Long output · 16,384-token combined context',
                 loc='left', fontweight='bold', pad=12)
    labels = (('默认 A','默认 B','短输入','满上下文') if zh else
              ('Default A','Default B','Short input','Full context'))
    inputs = [int(row['input_tokens']) for row in runs]
    outputs = [int(row['output_tokens']) for row in runs]
    ax.barh(labels,inputs,color=TEAL,height=.49,label='输入' if zh else 'Input')
    ax.barh(labels,outputs,left=inputs,color=BLUE,height=.49,label='输出' if zh else 'Output')
    for i, (left, right) in enumerate(zip(inputs, outputs)):
        ax.text(left + right / 2, i, f'{right:,}', color='white', ha='center', va='center', fontweight='bold')
    ax.text(4096, 3, '8,192', color='white', ha='center', va='center', fontweight='bold')
    ax.set_xlim(0,16800)
    ax.set_xticks([0,4096,8192,12288,16384], ['0','4,096','8,192','12,288','16,384'])
    ax.axvline(16384, color=INK, linestyle='--', linewidth=1)
    ax.invert_yaxis()
    ax.set_xlabel('token')
    ax.legend(loc='lower right', bbox_to_anchor=(1,1.02), ncols=2, frameon=False)
    finish(fig, lang, '03-context')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cjk-font', type=Path,
                        default=Path('/System/Library/Fonts/Hiragino Sans GB.ttc'))
    args = parser.parse_args()
    font_manager.fontManager.addfont(str(args.cjk_font))
    cjk = font_manager.FontProperties(fname=args.cjk_font).get_name()
    for lang in ('zh','en'):
        zh = lang == 'zh'
        plt.rcParams.update({'font.family':[cjk,'DejaVu Sans'] if zh else ['DejaVu Sans'],
                             'font.size':11, 'text.color':INK, 'axes.labelcolor':MUTED,
                             'axes.titlecolor':INK, 'figure.facecolor':'white'})
        text_chart(lang, zh)
        coding_chart(lang, zh)
        context_chart(lang, zh)


if __name__ == '__main__':
    main()

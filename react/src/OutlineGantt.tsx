import type { CSSProperties, ReactNode } from 'react';
import { flatten, readModel, type ViewNode } from './model';
import { deepUnit, niceStep, parseDate, yearLabel } from './ganttDates';
import './gantt.css';

export interface OutlineGanttProps {
  /** The same TimelineItems / TimelineSections / TimelineColumns a TimelineRail takes. */
  children?: ReactNode;
  /** The ends of the scale, as dates ("1000", "3000 BC"); by default those of the data. */
  from?: string;
  to?: string;
  /** The step of the scale, in years; by default a round number giving about six. */
  ticks?: number;
}

const PALETTE = 6;
const pct = (v: number, from: number, span: number) => Math.max(0, Math.min(100, ((v - from) / span) * 100));
const fmt = (x: number) => `${Math.round(x * 100) / 100}`;
const cls = (c: number) => `wt-gantt__c${((c - 1) % PALETTE) + 1}`;

/** The data as a Gantt chart: items with a date range are bars on one time scale, a single year is a dot. */
export function OutlineGantt({ children, from: fromProp, to: toProp, ticks: tickStep }: OutlineGanttProps) {
  return (
    <div className="tlv tlv-gantt">
      {readModel(children).map((col, ci) => (
        <div key={ci}>
          {col.title ? <div className="tlv__col-title">{col.title}</div> : null}
          <Chart nodes={col.nodes} fromProp={fromProp} toProp={toProp} tickStep={tickStep} />
        </div>
      ))}
    </div>
  );
}

function Chart({ nodes, fromProp, toProp, tickStep }: { nodes: ViewNode[]; fromProp?: string; toProp?: string; tickStep?: number }) {
  const rows: { node: ViewNode; depth: number; colour: number; sub: boolean; d: ReturnType<typeof parseDate> }[] = [];
  const colours = new Map<ViewNode, number>();
  let colour = 0, lo: number | null = null, hi: number | null = null, anyBC = false;
  for (const { node, depth, parent } of flatten(nodes)) {
    if (node.kind === 'section' && !parent) colour++;
    const c = node.kind === 'section' && !parent ? colour : parent ? colours.get(parent) ?? 1 : 1;
    colours.set(node, c);
    const d = node.kind === 'item' ? parseDate(node.date) : null;
    rows.push({ node, depth, colour: c, sub: !!parent && parent.kind === 'item', d });
    if (d) {
      lo = lo === null ? d.from : Math.min(lo, d.from);
      hi = hi === null ? d.to : Math.max(hi, d.to);
      if (d.from < 0) anyBC = true;
    }
  }
  const a = parseDate(fromProp), b = parseDate(toProp);
  const from = a ? a.from : lo, toRaw = b ? b.to : hi;
  if (from === null || toRaw === null) return null;
  const to = toRaw <= from ? from + 1 : toRaw;
  const span = to - from;
  if (from < 0) anyBC = true;
  const deep = deepUnit(from);
  const step = tickStep && tickStep > 0 ? tickStep : niceStep(span);
  const ticks: number[] = [];
  for (let t = Math.ceil(from / step) * step, n = 0; t <= to && n < 60; t += step, n++) ticks.push(t);

  return (
    <div className="wt-gantt">
      <div className="wt-gantt__plot">
        <div className="wt-gantt__grid" aria-hidden="true">
          {ticks.map((t) => <span key={t} style={{ left: `${fmt(pct(t, from, span))}%` }} />)}
        </div>
        <ol className="wt-gantt__rows">
          {rows.map(({ node, depth, colour: c, sub, d }, i) => {
            if (node.kind === 'section') {
              return (
                <li key={i} className={`wt-gantt__section ${cls(c)}`} style={depth ? { paddingLeft: `${depth * 1.2}em` } : undefined}>
                  <span className="wt-gantt__section-title">{node.title}</span>
                  {node.text ? <> <span className="wt-gantt__section-intro">{node.text}</span></> : null}
                </li>
              );
            }
            const left = d ? pct(d.from, from, span) : 0;
            const label: CSSProperties | undefined = sub ? { paddingLeft: '1em' } : undefined;
            const title = typeof node.date === 'string' || typeof node.date === 'number' ? String(node.date) : undefined;
            return (
              <li key={i} className={`wt-gantt__row ${cls(c)}`}>
                <span className="wt-gantt__label" style={label}>
                  {node.title ?? node.summary ?? node.text}
                  {node.date ? <span className="wt-gantt__when">{node.date}</span> : null}
                </span>
                <span className="wt-gantt__track">
                  {d && d.from === d.to ? <span className="wt-gantt__dot" style={{ left: `${fmt(left)}%` }} title={title} /> : null}
                  {d && d.from !== d.to ? (
                    <span className={'wt-gantt__bar' + (d.open ? ' wt-gantt__bar--open' : '')} title={title}
                      style={{ left: `${fmt(left)}%`, width: `${fmt(pct(d.to, from, span) - left)}%` }} />
                  ) : null}
                </span>
              </li>
            );
          })}
        </ol>
      </div>
      <div className="wt-gantt__scale" aria-hidden="true">
        {ticks.map((t) => {
          const x = pct(t, from, span);
          return (
            <span key={t} className={x < 4 ? 'wt-gantt__tick--first' : x > 96 ? 'wt-gantt__tick--last' : undefined} style={{ left: `${fmt(x)}%` }}>
              {yearLabel(t, anyBC, deep)}
            </span>
          );
        })}
      </div>
    </div>
  );
}

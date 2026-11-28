/*
 * <outline-gantt>: the data as a Gantt chart. Every item with a date range ("3000 BC – 500 BC", "420 kya – 200 kya",
 * "1950 – present") is a bar on one shared time scale; a single year is a dot. Sections are heading rows.
 * Same look and rules as Module:TimelineGantt on Wikipedia.
 *   <outline-gantt for="go" from="1000" to="2000" ticks="250"></outline-gantt>
 * Attributes: for, from, to (the ends of the scale), ticks (the step in years).
 */
import { h } from './util.js';
import { flatten } from './data.js';
import { ViewElement } from './view-element.js';
import { parseDate, niceStep, deepUnit, yearLabel } from './gantt-dates.js';
import ganttCss from './gantt.css.js';

const PALETTE = 6;
const pct = ( v, from, span ) => Math.max( 0, Math.min( 100, ( v - from ) / span * 100 ) );
const fmt = ( x ) => String( Math.round( x * 100 ) / 100 );

export class OutlineGantt extends ViewElement {
	static get observedAttributes() { return [ ...ViewElement.observedAttributes, 'from', 'to', 'ticks' ]; }
	draw( model ) {
		const root = h( 'div', 'view view-gantt' );
		const style = document.createElement( 'style' );
		style.textContent = ganttCss;
		root.append( style );
		for ( const col of model.columns ) {
			if ( col.title ) { root.append( h( 'div', 'view__col-title', null, col.title ) ); }
			root.append( this.#chart( col.nodes ) );
		}
		return root;
	}
	#chart( nodes ) {
		const rows = [];
		let lo = null, hi = null, colour = 0, anyBC = false;
		const colours = new Map();
		for ( const r of flatten( nodes ) ) {
			const { node, depth, parent } = r;
			if ( node.kind === 'section' ) {
				if ( !parent ) { colour++; }
				colours.set( node, parent ? ( colours.get( parent ) || 1 ) : colour );
				rows.push( { section: node, depth, colour: colours.get( node ) } );
				continue;
			}
			const d = parseDate( node.date );
			colours.set( node, parent ? ( colours.get( parent ) || 1 ) : 1 );
			rows.push( { item: node, depth, colour: colours.get( node ), sub: !!parent && parent.kind === 'item', d } );
			if ( d ) {
				lo = lo === null ? d.from : Math.min( lo, d.from ); hi = hi === null ? d.to : Math.max( hi, d.to );
				if ( d.from < 0 ) { anyBC = true; }
			}
		}
		const a = parseDate( this.getAttribute( 'from' ) ), b = parseDate( this.getAttribute( 'to' ) );
		let from = a ? a.from : lo, to = b ? b.to : hi;
		if ( from === null || to === null ) { return document.createDocumentFragment(); }
		if ( to <= from ) { to = from + 1; }
		const span = to - from;
		if ( from < 0 ) { anyBC = true; }
		const deep = deepUnit( from );

		const step = Number( this.getAttribute( 'ticks' ) ) > 0 ? Number( this.getAttribute( 'ticks' ) ) : niceStep( span );
		const ticks = [];
		for ( let t = Math.ceil( from / step ) * step, n = 0; t <= to && n < 60; t += step, n++ ) { ticks.push( t ); }

		const grid = h( 'div', 'wt-gantt__grid', { 'aria-hidden': 'true' },
			...ticks.map( ( t ) => h( 'span', '', { style: 'left:' + fmt( pct( t, from, span ) ) + '%' } ) ) );
		const ol = h( 'ol', 'wt-gantt__rows' );
		for ( const r of rows ) {
			if ( r.section ) {
				const li = h( 'li', 'wt-gantt__section wt-gantt__c' + ( ( r.colour - 1 ) % PALETTE + 1 ), null,
					h( 'span', 'wt-gantt__section-title', null, r.section.title ) );
				if ( r.depth ) { li.style.paddingLeft = ( r.depth * 1.2 ) + 'em'; }
				if ( r.section.text ) { li.append( ' ', h( 'span', 'wt-gantt__section-intro', null, r.section.content() ) ); }
				ol.append( li );
				continue;
			}
			const n = r.item;
			const label = h( 'span', 'wt-gantt__label', null, n.title || n.summary || n.text || '' );
			if ( r.sub ) { label.style.paddingLeft = '1em'; }
			if ( n.date ) { label.append( h( 'span', 'wt-gantt__when', null, n.date ) ); }
			const track = h( 'span', 'wt-gantt__track' );
			if ( r.d ) {
				const left = pct( r.d.from, from, span );
				if ( r.d.from === r.d.to ) {
					track.append( h( 'span', 'wt-gantt__dot', { style: 'left:' + fmt( left ) + '%', title: n.date } ) );
				} else {
					track.append( h( 'span', 'wt-gantt__bar' + ( r.d.open ? ' wt-gantt__bar--open' : '' ),
						{ style: 'left:' + fmt( left ) + '%;width:' + fmt( pct( r.d.to, from, span ) - left ) + '%', title: n.date } ) );
				}
			}
			ol.append( h( 'li', 'wt-gantt__row wt-gantt__c' + ( ( r.colour - 1 ) % PALETTE + 1 ), null, label, track ) );
		}
		const scale = h( 'div', 'wt-gantt__scale', { 'aria-hidden': 'true' } );
		for ( const t of ticks ) {
			const x = pct( t, from, span );
			scale.append( h( 'span', x < 4 ? 'wt-gantt__tick--first' : x > 96 ? 'wt-gantt__tick--last' : '',
				{ style: 'left:' + fmt( x ) + '%' }, yearLabel( t, anyBC, deep ) ) );
		}
		return h( 'div', 'wt-gantt', null, h( 'div', 'wt-gantt__plot', null, grid, ol ), scale );
	}
}
if ( !customElements.get( 'outline-gantt' ) ) { customElements.define( 'outline-gantt', OutlineGantt ); }

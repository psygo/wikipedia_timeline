/*
 * Dates for the Gantt view: "3000 BC – 500 BC", "3000–2500 BC", "1846", "c. 1800 – 1600 BC", "500 – present",
 * "3.3 mya", "420 kya – 200 kya", "40,000 years ago". The same rules as Module:TimelineGantt (Lua).
 * BC is a negative year; years before the present are negative too.
 */
const thisYear = () => new Date().getFullYear();

const plain = ( s ) => String( s ?? '' ).replace( /<[^>]*>/g, '' ).replace( /[–—−]/g, '-' ).replace( / /g, ' ' ).replace( /\s+/g, ' ' ).trim();

function readEnd( s ) {
	const l = s.toLowerCase();
	if ( /present|^\s*now|ongoing|today/.test( l ) ) { return { now: true }; }
	const m = s.match( /\d[\d,]*\.?\d*/ );
	if ( !m ) { return null; }
	const n = parseFloat( m[ 0 ].replace( /,/g, '' ) );
	if ( Number.isNaN( n ) ) { return null; }
	let ago = null;
	if ( /mya|\bma\b/.test( l ) ) { ago = 1000000; } else if ( /kya|\bka\b/.test( l ) ) { ago = 1000; } else if ( /years? ago|\bya\b/.test( l ) ) { ago = 1; }
	let era = null;
	if ( !ago ) {
		if ( /bce|\bbc\b|b\.c\./.test( l ) ) { era = 'BC'; } else if ( /\bce\b|\bad\b|a\.d\./.test( l ) ) { era = 'AD'; }
	}
	return { n, era, ago };
}

const value = ( e ) => e.now ? thisYear() : e.ago ? -e.n * e.ago : e.era === 'BC' ? -e.n : e.n;

/** { from, to, open } (numbers), or null if the text has no readable date. */
export function parseDate( raw ) {
	const s = plain( raw );
	if ( !s ) { return null; }
	let a = null, b = null;
	let m = s.match( /^(.*?)\s*-\s*(.+)$/ ) || s.match( /^(.*?)\s+to\s+(.+)$/ );
	let ea, eb = null;
	if ( m && m[ 1 ] ) { a = m[ 1 ]; b = m[ 2 ]; ea = readEnd( a ); eb = readEnd( b ); } else { ea = readEnd( s ); }
	if ( !ea ) { return null; }
	if ( !eb ) {
		if ( a && b ) { return null; }
		const v = value( ea );
		return { from: v, to: v, open: false };
	}
	if ( eb.ago && !ea.ago && !ea.now && !ea.era ) { ea.ago = eb.ago; }
	if ( !ea.now && !ea.era && !ea.ago ) { ea.era = eb.era || 'AD'; }
	if ( !eb.now && !eb.era && !eb.ago ) { eb.era = ( ea.era === 'BC' && eb.n <= ea.n ) ? 'BC' : 'AD'; }
	let x = value( ea ), y = value( eb );
	if ( y < x ) { [ x, y ] = [ y, x ]; }
	return { from: x, to: y, open: !!eb.now };
}

const num = ( x ) => String( Math.round( x * 100 ) / 100 );

export function niceStep( span ) {
	const raw = span / 6, mag = Math.pow( 10, Math.floor( Math.log10( raw ) ) );
	for ( const m of [ 1, 2, 2.5, 5, 10 ] ) { if ( m * mag >= raw ) { return m * mag; } }
	return 10 * mag;
}

/** The unit the scale is labelled in: 'mya' and 'kya' when it starts far back, else null. */
export const deepUnit = ( from ) => from <= -1000000 ? 'mya' : from <= -30000 ? 'kya' : null;

export function yearLabel( y, anyBC, deep ) {
	if ( deep === 'mya' ) { return y === 0 ? 'now' : num( -y / 1000000 ) + ' mya'; }
	if ( deep === 'kya' ) { return y === 0 ? 'now' : num( -y / 1000 ) + ' kya'; }
	if ( y < 0 ) { return -y + ' BC'; }
	return anyBC ? ( y === 0 ? '1 AD' : y + ' AD' ) : String( y );
}

/** Decode public Cashu token structure locally. This does not verify signatures or spent status. */
export type GiftInfo = { kind: "cashu" | "blitz" | "unknown"; amount?: number; unit?: string };

function decodeBase64(input: string): Uint8Array {
  const normalized = input.replace(/-/g, "+").replace(/_/g, "/");
  const binary = atob(normalized.padEnd(Math.ceil(normalized.length / 4) * 4, "="));
  return Uint8Array.from(binary, c => c.charCodeAt(0));
}

// The Cashu V4 wire format is a small CBOR map. This reader rejects indefinite
// lengths, tags and oversized structures rather than guessing about bad input.
function readCbor(bytes: Uint8Array): unknown {
  let pos = 0;
  const read = (depth: number): unknown => {
    if (depth > 30 || pos >= bytes.length) throw Error("invalid CBOR");
    const first = bytes[pos++], type = first >> 5, extra = first & 31;
    let size = extra;
    if (extra >= 24) {
      const count = ({24: 1, 25: 2, 26: 4, 27: 8} as Record<number, number>)[extra];
      if (!count || pos + count > bytes.length) throw Error("invalid length");
      size = 0;
      for (let i = 0; i < count; i++) size = size * 256 + bytes[pos++];
    }
    if (!Number.isSafeInteger(size) || (type >= 2 && type <= 5 && size > 1000000)) throw Error("too large");
    if (type === 0) return size;
    if (type === 1) return -1 - size;
    if (type === 2 || type === 3) {
      if (pos + size > bytes.length) throw Error("truncated");
      const part = bytes.slice(pos, pos + size); pos += size;
      return type === 2 ? part : new TextDecoder("utf-8", {fatal: true}).decode(part);
    }
    if (type === 4) return Array.from({length: size}, () => read(depth + 1));
    if (type === 5) {
      const map: Record<string, unknown> = Object.create(null);
      for (let i = 0; i < size; i++) { const key = read(depth + 1); if (typeof key !== "string") throw Error("invalid key"); map[key] = read(depth + 1); }
      return map;
    }
    if (type === 7 && extra === 20) return false;
    if (type === 7 && extra === 21) return true;
    if (type === 7 && extra === 22) return null;
    throw Error("unsupported CBOR");
  };
  const value = read(0); if (pos !== bytes.length) throw Error("trailing bytes"); return value;
}
function object(x: unknown): Record<string, unknown> { if (!x || typeof x !== "object" || Array.isArray(x)) throw Error("invalid object"); return x as Record<string, unknown>; }
function total(values: unknown[]): number {
  if (!values.length || values.length > 10000) throw Error("invalid proofs");
  let sum = 0;
  for (const value of values) { if (typeof value !== "number" || !Number.isSafeInteger(value) || value <= 0) throw Error("invalid amount"); sum += value; }
  if (!Number.isSafeInteger(sum)) throw Error("invalid total"); return sum;
}
export function inspectGift(input: string): GiftInfo {
  const text = input.trim();
  const match = text.match(/cashu[AB][A-Za-z0-9_\-=]+/);
  if (match) try {
    const token = match[0], bytes = decodeBase64(token.slice(6));
    if (token[5] === "A") {
      const doc = object(JSON.parse(new TextDecoder("utf-8", {fatal: true}).decode(bytes)));
      if (!Array.isArray(doc.token)) throw Error("invalid token");
      const proofs = doc.token.flatMap(group => { const g = object(group); if (!Array.isArray(g.proofs) || typeof g.mint !== "string") throw Error("invalid proofs"); return g.proofs.map(proof => object(proof).amount); });
      const unit = typeof doc.unit === "string" ? doc.unit : "sat";
      return {kind: "cashu", amount: total(proofs), unit};
    }
    const doc = object(readCbor(bytes));
    if (!Array.isArray(doc.t) || typeof doc.m !== "string" || typeof doc.u !== "string") throw Error("invalid token");
    const proofs = doc.t.flatMap(group => { const g = object(group); if (!Array.isArray(g.p)) throw Error("invalid proofs"); return g.p.map(proof => object(proof).a); });
    return {kind: "cashu", amount: total(proofs), unit: doc.u};
  } catch { return {kind: "unknown"}; }
  if (/^https:\/\/(?:www\.)?blitzwalletapp\.com\/gift\/[^#/?]+#[A-Za-z0-9_-]+$/i.test(text) || /^blitz(?:-wallet|wallet):\/\/gift\/[^/]+\/[A-Za-z0-9_-]+$/i.test(text)) return {kind: "blitz"};
  return {kind: "unknown"};
}

export function blitzGiftId(input: string): string | null {
 const value=input.trim();
 const match=value.match(/^https:\/\/(?:www\.)?blitzwalletapp\.com\/gift\/([0-9a-f-]{36})#[A-Za-z0-9_-]+$/i) || value.match(/^blitz(?:-wallet|wallet):\/\/gift\/([0-9a-f-]{36})\/[A-Za-z0-9_-]+$/i);
 return match && /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(match[1]) ? match[1] : null;
}

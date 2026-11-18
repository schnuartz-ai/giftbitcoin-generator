import { test } from "node:test";
import { strict as assert } from "node:assert";
import { inspectGift, blitzGiftId } from "../src/gift-data.ts";
const encode = (v: unknown) => Buffer.from(JSON.stringify(v)).toString("base64url");
test("Cashu V3 sums proofs and preserves the unit", () => {
 const token = "cashuA" + encode({token:[{mint:"https://example.com",proofs:[{amount:8},{amount:2}]}],unit:"sat"});
 assert.deepEqual(inspectGift(token),{kind:"cashu",amount:10,unit:"sat"});
});
test("Cashu V4 decodes a CBOR token", () => {
 const bytes=Buffer.from("a3616d6968747470733a2f2f78617563736174617481a1617082a1616108a1616102","hex");
 assert.deepEqual(inspectGift("cashuB" + bytes.toString("base64url")),{kind:"cashu",amount:10,unit:"sat"});
});
test("malformed and truncated tokens are not presented as value", () => {
 assert.deepEqual(inspectGift("cashuBaaaa"),{kind:"unknown"});
 const bad="cashuA"+encode({token:[{mint:"https://example.com",proofs:[{amount:-1}]}],unit:"sat"});
 assert.deepEqual(inspectGift(bad),{kind:"unknown"});
});
test("Blitz lookup extracts only the UUID", () => {
 const value="https://blitzwalletapp.com/gift/11111111-1111-4111-8111-111111111111#secret";
 assert.deepEqual(inspectGift(value),{kind:"blitz"});
 assert.equal(blitzGiftId(value),"11111111-1111-4111-8111-111111111111");
 assert.equal(blitzGiftId("https://evil.example/gift/11111111-1111-4111-8111-111111111111#secret"),null);
});

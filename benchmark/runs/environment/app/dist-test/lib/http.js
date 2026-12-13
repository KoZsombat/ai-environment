"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.readJsonBody = readJsonBody;
exports.parseAccountId = parseAccountId;
exports.errorResponse = errorResponse;
const server_1 = require("next/server");
const store_1 = require("./store");
async function readJsonBody(request) {
    let body;
    try {
        body = await request.json();
    }
    catch {
        throw new store_1.StoreError(400, 'Invalid JSON body');
    }
    if (body === null || typeof body !== 'object' || Array.isArray(body)) {
        throw new store_1.StoreError(400, 'JSON body must be an object');
    }
    return body;
}
function parseAccountId(raw) {
    if (!/^\d+$/.test(raw)) {
        throw new store_1.StoreError(404, 'Account not found');
    }
    const id = Number(raw);
    if (!Number.isSafeInteger(id) || id <= 0) {
        throw new store_1.StoreError(404, 'Account not found');
    }
    return id;
}
function errorResponse(error) {
    if (error instanceof store_1.StoreError) {
        return server_1.NextResponse.json({ error: error.message }, { status: error.status });
    }
    console.error(error);
    return server_1.NextResponse.json({ error: 'Internal server error' }, { status: 500 });
}

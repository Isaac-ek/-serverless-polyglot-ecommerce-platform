const { DynamoDBClient } = require("@aws-sdk/client-dynamodb");
const { DynamoDBDocumentClient, GetCommand, PutCommand } = require("@aws-sdk/lib-dynamodb");
const crypto = require("crypto");

const client = DynamoDBDocumentClient.from(new DynamoDBClient({}));
const TABLE_NAME = process.env.TABLE_NAME;
const TTL_HOURS = parseInt(process.env.BASKET_TTL_HOURS || "72", 10);

function response(statusCode, body, correlationId) {
  return {
    statusCode,
    headers: {
      "Content-Type": "application/json",
      "Access-Control-Allow-Origin": "*",
      "x-correlation-id": correlationId,
    },
    body: JSON.stringify(body),
  };
}

function getClaims(event) {
  return event.requestContext?.authorizer?.claims || event.requestContext?.authorizer?.jwt?.claims || {};
}

async function loadBasket(userId) {
  const result = await client.send(
    new GetCommand({
      TableName: TABLE_NAME,
      Key: { PK: `USER#${userId}`, SK: "BASKET" },
    }),
  );
  return result.Item || { PK: `USER#${userId}`, SK: "BASKET", entityType: "Basket", items: [], version: 0 };
}

async function saveBasket(item, expectedVersion) {
  await client.send(
    new PutCommand({
      TableName: TABLE_NAME,
      Item: item,
      ConditionExpression: "attribute_not_exists(PK) OR version = :version",
      ExpressionAttributeValues: {
        ":version": expectedVersion,
      },
    }),
  );
}

exports.handler = async (event) => {
  const correlationId = event.headers?.["x-correlation-id"] || crypto.randomUUID();
  const claims = getClaims(event);
  const userId = claims.sub;
  if (!userId) {
    return response(401, { message: "Unauthorized" }, correlationId);
  }

  const now = Math.floor(Date.now() / 1000);
  const expiresAt = now + TTL_HOURS * 3600;
  const basket = await loadBasket(userId);
  const expectedVersion = basket.version || 0;

  if (event.httpMethod === "GET" && event.path === "/basket") {
    return response(200, basket, correlationId);
  }

  if (event.httpMethod === "POST" && event.path === "/basket/items") {
    const payload = JSON.parse(event.body || "{}");
    const existing = basket.items.find((item) => item.sku === payload.sku);
    if (existing) {
      existing.quantity += payload.quantity;
    } else {
      basket.items.push(payload);
    }
  } else if (event.httpMethod === "PUT" && event.pathParameters?.sku) {
    const payload = JSON.parse(event.body || "{}");
    basket.items = basket.items.map((item) =>
      item.sku === event.pathParameters.sku ? { ...item, quantity: payload.quantity } : item,
    );
  } else if (event.httpMethod === "DELETE" && event.pathParameters?.sku) {
    basket.items = basket.items.filter((item) => item.sku !== event.pathParameters.sku);
  } else {
    return response(404, { message: "Not found" }, correlationId);
  }

  const updatedBasket = {
    ...basket,
    expiresAt,
    updatedAt: now,
    version: expectedVersion + 1,
    GSI1PK: "ENTITY#BASKET",
    GSI1SK: `USER#${userId}`,
  };
  await saveBasket(updatedBasket, expectedVersion);
  return response(200, updatedBasket, correlationId);
};

exports._private = {
  response,
  getClaims,
};

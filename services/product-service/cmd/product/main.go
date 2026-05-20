package main

import (
	"context"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
	"time"

	"github.com/aws/aws-lambda-go/events"
	"github.com/aws/aws-lambda-go/lambda"
	awsconfig "github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/feature/dynamodb/attributevalue"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
)

type Product struct {
	PK                 string  `dynamodbav:"PK,omitempty" json:"-"`
	SK                 string  `dynamodbav:"SK,omitempty" json:"-"`
	EntityType         string  `dynamodbav:"entityType" json:"entityType"`
	SKU                string  `dynamodbav:"sku" json:"sku"`
	Name               string  `dynamodbav:"name" json:"name"`
	NameNormalized     string  `dynamodbav:"nameNormalized" json:"-"`
	Description        string  `dynamodbav:"description,omitempty" json:"description,omitempty"`
	Category           string  `dynamodbav:"category" json:"category"`
	Price              float64 `dynamodbav:"price" json:"price"`
	Currency           string  `dynamodbav:"currency" json:"currency"`
	Inventory          int     `dynamodbav:"inventory" json:"inventory"`
	Version            int     `dynamodbav:"version" json:"version"`
	CreatedAt          int64   `dynamodbav:"createdAt" json:"createdAt"`
	UpdatedAt          int64   `dynamodbav:"updatedAt" json:"updatedAt"`
	GSI1PK             string  `dynamodbav:"GSI1PK,omitempty" json:"-"`
	GSI1SK             string  `dynamodbav:"GSI1SK,omitempty" json:"-"`
	GSI2PK             string  `dynamodbav:"GSI2PK,omitempty" json:"-"`
	GSI2SK             string  `dynamodbav:"GSI2SK,omitempty" json:"-"`
}

type ProductRequest struct {
	SKU         string  `json:"sku"`
	Name        string  `json:"name"`
	Description string  `json:"description"`
	Category    string  `json:"category"`
	Price       float64 `json:"price"`
	Currency    string  `json:"currency"`
	Inventory   int     `json:"inventory"`
}

type server struct {
	tableName string
	db        *dynamodb.Client
}

func main() {
	cfg, err := awsconfig.LoadDefaultConfig(context.Background())
	if err != nil {
		panic(err)
	}
	s := server{
		tableName: os.Getenv("TABLE_NAME"),
		db:        dynamodb.NewFromConfig(cfg),
	}
	lambda.Start(s.handle)
}

func (s server) handle(ctx context.Context, event events.APIGatewayProxyRequest) (events.APIGatewayProxyResponse, error) {
	switch {
	case event.HTTPMethod == "POST" && event.Path == "/products":
		return s.createProduct(ctx, event)
	case event.HTTPMethod == "GET" && event.Path == "/products/search":
		return s.searchProducts(ctx, event)
	case event.HTTPMethod == "GET" && event.Path == "/products":
		return s.listProducts(ctx, event)
	default:
		return response(404, map[string]string{"message": "not found"})
	}
}

func (s server) createProduct(ctx context.Context, event events.APIGatewayProxyRequest) (events.APIGatewayProxyResponse, error) {
	if !hasAdminRole(event) {
		return response(403, map[string]string{"message": "admin role required"})
	}
	var payload ProductRequest
	if err := json.Unmarshal([]byte(event.Body), &payload); err != nil {
		return response(400, map[string]string{"message": "invalid payload"})
	}
	now := time.Now().Unix()
	nameNormalized := normalize(payload.Name)
	product := Product{
		PK:             "PRODUCT",
		SK:             fmt.Sprintf("SKU#%s", payload.SKU),
		EntityType:     "Product",
		SKU:            payload.SKU,
		Name:           payload.Name,
		NameNormalized: nameNormalized,
		Description:    payload.Description,
		Category:       payload.Category,
		Price:          payload.Price,
		Currency:       payload.Currency,
		Inventory:      payload.Inventory,
		Version:        1,
		CreatedAt:      now,
		UpdatedAt:      now,
		GSI1PK:         fmt.Sprintf("CATEGORY#%s", strings.ToUpper(payload.Category)),
		GSI1SK:         fmt.Sprintf("NAME#%s#SKU#%s", nameNormalized, payload.SKU),
		GSI2PK:         "SEARCH",
		GSI2SK:         fmt.Sprintf("%s#SKU#%s", nameNormalized, payload.SKU),
	}
	item, _ := attributevalue.MarshalMap(product)
	_, err := s.db.PutItem(ctx, &dynamodb.PutItemInput{
		TableName:           &s.tableName,
		Item:                item,
		ConditionExpression: strPtr("attribute_not_exists(PK) AND attribute_not_exists(SK)"),
	})
	if err != nil {
		return response(409, map[string]string{"message": "product already exists"})
	}
	return response(201, product)
}

func (s server) listProducts(ctx context.Context, event events.APIGatewayProxyRequest) (events.APIGatewayProxyResponse, error) {
	limit := getLimit(event.QueryStringParameters["limit"])
	category := strings.TrimSpace(event.QueryStringParameters["category"])
	var input *dynamodb.QueryInput
	if category != "" {
		input = &dynamodb.QueryInput{
			TableName:              &s.tableName,
			IndexName:              strPtr("GSI1"),
			KeyConditionExpression: strPtr("GSI1PK = :pk"),
			ExpressionAttributeValues: map[string]types.AttributeValue{
				":pk": &types.AttributeValueMemberS{Value: fmt.Sprintf("CATEGORY#%s", strings.ToUpper(category))},
			},
			Limit:             &limit,
			ExclusiveStartKey: decodeToken(event.QueryStringParameters["nextToken"]),
		}
	} else {
		input = &dynamodb.QueryInput{
			TableName:              &s.tableName,
			KeyConditionExpression: strPtr("PK = :pk"),
			ExpressionAttributeValues: map[string]types.AttributeValue{
				":pk": &types.AttributeValueMemberS{Value: "PRODUCT"},
			},
			Limit:             &limit,
			ExclusiveStartKey: decodeToken(event.QueryStringParameters["nextToken"]),
		}
	}
	out, err := s.db.Query(ctx, input)
	if err != nil {
		return response(500, map[string]string{"message": "query failed"})
	}
	products := make([]Product, 0, len(out.Items))
	if err := attributevalue.UnmarshalListOfMaps(out.Items, &products); err != nil {
		return response(500, map[string]string{"message": "unmarshal failed"})
	}
	sort.Slice(products, func(i, j int) bool { return products[i].Name < products[j].Name })
	return response(200, map[string]any{
		"items":     products,
		"nextToken": encodeToken(out.LastEvaluatedKey),
	})
}

func (s server) searchProducts(ctx context.Context, event events.APIGatewayProxyRequest) (events.APIGatewayProxyResponse, error) {
	query := normalize(event.QueryStringParameters["q"])
	if query == "" {
		return response(400, map[string]string{"message": "q is required"})
	}
	limit := getLimit(event.QueryStringParameters["limit"])
	out, err := s.db.Query(ctx, &dynamodb.QueryInput{
		TableName:              &s.tableName,
		IndexName:              strPtr("GSI2"),
		KeyConditionExpression: strPtr("GSI2PK = :pk AND begins_with(GSI2SK, :prefix)"),
		ExpressionAttributeValues: map[string]types.AttributeValue{
			":pk":     &types.AttributeValueMemberS{Value: "SEARCH"},
			":prefix": &types.AttributeValueMemberS{Value: query},
		},
		Limit:             &limit,
		ExclusiveStartKey: decodeToken(event.QueryStringParameters["nextToken"]),
	})
	if err != nil {
		return response(500, map[string]string{"message": "search failed"})
	}
	products := make([]Product, 0, len(out.Items))
	if err := attributevalue.UnmarshalListOfMaps(out.Items, &products); err != nil {
		return response(500, map[string]string{"message": "unmarshal failed"})
	}
	return response(200, map[string]any{
		"items":     products,
		"nextToken": encodeToken(out.LastEvaluatedKey),
	})
}

func getLimit(raw string) int32 {
	if raw == "" {
		return 20
	}
	value, err := strconv.Atoi(raw)
	if err != nil || value < 1 || value > 100 {
		return 20
	}
	return int32(value)
}

func normalize(input string) string {
	return strings.ToLower(strings.TrimSpace(input))
}

func response(statusCode int, body any) (events.APIGatewayProxyResponse, error) {
	payload, _ := json.Marshal(body)
	return events.APIGatewayProxyResponse{
		StatusCode: statusCode,
		Headers: map[string]string{
			"Content-Type":                "application/json",
			"Access-Control-Allow-Origin": "*",
		},
		Body: string(payload),
	}, nil
}

func hasAdminRole(event events.APIGatewayProxyRequest) bool {
	groupsValue, ok := event.RequestContext.Authorizer["claims"].(map[string]any)
	if !ok {
		return false
	}
	groups := fmt.Sprint(groupsValue["cognito:groups"])
	return strings.Contains(groups, "admin")
}

func strPtr(v string) *string {
	return &v
}

func encodeToken(key map[string]types.AttributeValue) string {
	if len(key) == 0 {
		return ""
	}
	payload, _ := json.Marshal(key)
	return base64.StdEncoding.EncodeToString(payload)
}

func decodeToken(token string) map[string]types.AttributeValue {
	if token == "" {
		return nil
	}
	decoded, err := base64.StdEncoding.DecodeString(token)
	if err != nil {
		return nil
	}
	var key map[string]types.AttributeValue
	if err := json.Unmarshal(decoded, &key); err != nil {
		return nil
	}
	return key
}


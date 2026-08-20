from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import boto3
from botocore.exceptions import ClientError
import uuid
from datetime import datetime, timezone
from decimal import Decimal

app = FastAPI(title="Lab5 DynamoDB CRUD API")

dynamodb = boto3.resource("dynamodb", region_name="ap-south-1")
table = dynamodb.Table("Lab5RecipesTable")


class Recipe(BaseModel):
    name: str
    prep_time_minutes: int
    is_vegetarian: bool
    ingredients: List[str]
    nutrition: dict


class RecipeUpdate(BaseModel):
    name: Optional[str] = None
    prep_time_minutes: Optional[int] = None
    is_vegetarian: Optional[bool] = None
    ingredients: Optional[List[str]] = None
    nutrition: Optional[dict] = None


def float_to_decimal(obj):
    if isinstance(obj, list):
        return [float_to_decimal(i) for i in obj]
    if isinstance(obj, dict):
        return {k: float_to_decimal(v) for k, v in obj.items()}
    if isinstance(obj, float):
        return Decimal(str(obj))
    return obj


def decimal_to_native(obj):
    if isinstance(obj, list):
        return [decimal_to_native(i) for i in obj]
    if isinstance(obj, dict):
        return {k: decimal_to_native(v) for k, v in obj.items()}
    if isinstance(obj, Decimal):
        return int(obj) if obj % 1 == 0 else float(obj)
    return obj


@app.get("/")
def root():
    return {"status": "ok", "service": "Lab5 DynamoDB CRUD API"}


@app.post("/recipes")
def create_recipe(recipe: Recipe):
    recipe_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    item = {
        "recipe_id": recipe_id,
        "created_at": created_at,
        "name": recipe.name,
        "prep_time_minutes": recipe.prep_time_minutes,
        "is_vegetarian": recipe.is_vegetarian,
        "ingredients": recipe.ingredients,
        "nutrition": float_to_decimal(recipe.nutrition),
    }
    try:
        table.put_item(Item=item)
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {
        "message": "Recipe created",
        "recipe_id": recipe_id,
        "created_at": created_at,
        "item": decimal_to_native(item),
    }


@app.get("/recipes/{recipe_id}")
def get_recipe(recipe_id: str, created_at: str):
    try:
        response = table.get_item(Key={"recipe_id": recipe_id, "created_at": created_at})
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))
    item = response.get("Item")
    if not item:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return decimal_to_native(item)


@app.get("/recipes")
def list_recipes():
    try:
        response = table.scan()
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))
    items = response.get("Items", [])
    return {"count": len(items), "items": decimal_to_native(items)}


@app.put("/recipes/{recipe_id}")
def update_recipe(recipe_id: str, created_at: str, updates: RecipeUpdate):
    existing = table.get_item(Key={"recipe_id": recipe_id, "created_at": created_at}).get("Item")
    if not existing:
        raise HTTPException(status_code=404, detail="Recipe not found")

    update_fields = updates.dict(exclude_unset=True)
    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    expr_names = {}
    expr_values = {}
    set_clauses = []
    for key, value in update_fields.items():
        if key == "nutrition":
            value = float_to_decimal(value)
        placeholder_name = f"#{key}"
        placeholder_value = f":{key}"
        expr_names[placeholder_name] = key
        expr_values[placeholder_value] = value
        set_clauses.append(f"{placeholder_name} = {placeholder_value}")

    update_expression = "SET " + ", ".join(set_clauses)

    try:
        table.update_item(
            Key={"recipe_id": recipe_id, "created_at": created_at},
            UpdateExpression=update_expression,
            ExpressionAttributeNames=expr_names,
            ExpressionAttributeValues=expr_values,
        )
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

    updated = table.get_item(Key={"recipe_id": recipe_id, "created_at": created_at}).get("Item")
    return {"message": "Recipe updated", "item": decimal_to_native(updated)}


@app.delete("/recipes/{recipe_id}")
def delete_recipe(recipe_id: str, created_at: str):
    existing = table.get_item(Key={"recipe_id": recipe_id, "created_at": created_at}).get("Item")
    if not existing:
        raise HTTPException(status_code=404, detail="Recipe not found")
    try:
        table.delete_item(Key={"recipe_id": recipe_id, "created_at": created_at})
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"message": "Recipe deleted", "recipe_id": recipe_id}

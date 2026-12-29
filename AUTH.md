# Signing in to the deployed API

Every route except `/api/health` needs a signed-in user, and only an admin can create accounts. For a
local server, use `LOCAL_USER_ID` instead, as the [README](README.md#quick-start) shows.

You need `jq`, Terraform, and an AWS login that can manage the user pool. Run everything from the repo
root, in one terminal, because later steps use variables set in earlier ones.

## Set up the terminal

```bash
terraform -chdir=infrastructure init
POOL_ID=$(terraform -chdir=infrastructure output -raw cognito_user_pool_id)
CLIENT_ID=$(terraform -chdir=infrastructure output -raw cognito_client_id)
API_URL=$(terraform -chdir=infrastructure output -raw api_gateway_url)

EMAIL=you@example.com
printf 'Password: '; read -rs PASSWORD; echo
```

## Create a test account

Skip this if you already have one. The password needs at least 12 characters.

```bash
aws cognito-idp admin-create-user --user-pool-id "$POOL_ID" --username "$EMAIL" \
  --user-attributes Name=email,Value="$EMAIL" Name=email_verified,Value=true --message-action SUPPRESS
aws cognito-idp admin-set-user-password --user-pool-id "$POOL_ID" --username "$EMAIL" \
  --password "$PASSWORD" --permanent
```

## Sign in and call the API

The token lasts 60 minutes. Sign in again for a new one.

```bash
TOKEN=$(aws cognito-idp initiate-auth --client-id "$CLIENT_ID" --auth-flow USER_PASSWORD_AUTH \
  --auth-parameters "$(jq -n --arg u "$EMAIL" --arg p "$PASSWORD" '{USERNAME: $u, PASSWORD: $p}')" \
  --query AuthenticationResult.AccessToken --output text)

curl -H "Authorization: Bearer $TOKEN" "$API_URL/api/v1/weather/current?latitude=51.5&longitude=-0.1"
```

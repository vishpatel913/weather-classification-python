# weather-classification-python

## Local Development

### Setting up env

```bash
python3 -m venv venv
source venv/bin/activate
python3 -m pip install requirements-dev.txt
```

### Running

Weather endpoints need a signed-in user. Nobody can sign in to a local server, so `LOCAL_USER_ID` stands
in for one, and any value works. Set it here or in `.env`. It has no effect once deployed.

```bash
LOCAL_USER_ID=local-user python3 -m app.main
```

Then open http://localhost:8080/dev/api/v1/weather/current?latitude=51.5&longitude=-0.1

## Calling the deployed API

Every route except `/api/health` needs a signed-in user, and only an admin can create accounts. This
needs `jq`, Terraform, and an AWS login that can manage the user pool.

Create a test account. The password needs at least 12 characters:

```bash
terraform -chdir=infrastructure init
POOL_ID=$(terraform -chdir=infrastructure output -raw cognito_user_pool_id)
EMAIL=you@example.com
printf 'Password: '; read -rs PASSWORD; echo

aws cognito-idp admin-create-user --user-pool-id "$POOL_ID" --username "$EMAIL" \
  --user-attributes Name=email,Value="$EMAIL" Name=email_verified,Value=true --message-action SUPPRESS
aws cognito-idp admin-set-user-password --user-pool-id "$POOL_ID" --username "$EMAIL" \
  --password "$PASSWORD" --permanent
```

Sign in, then use the token, which lasts 60 minutes:

```bash
CLIENT_ID=$(terraform -chdir=infrastructure output -raw cognito_client_id)
API_URL=$(terraform -chdir=infrastructure output -raw api_gateway_url)
TOKEN=$(aws cognito-idp initiate-auth --client-id "$CLIENT_ID" --auth-flow USER_PASSWORD_AUTH \
  --auth-parameters "$(jq -n --arg u "$EMAIL" --arg p "$PASSWORD" '{USERNAME: $u, PASSWORD: $p}')" \
  --query AuthenticationResult.AccessToken --output text)

curl -H "Authorization: Bearer $TOKEN" "$API_URL/api/v1/weather/current?latitude=51.5&longitude=-0.1"
```

param(
    [string]$McpUrl = "https://xmemo.dev/mcp"
)

$ErrorActionPreference = "Stop"

$result = [ordered]@{
    mcpUrl = $McpUrl
    hasXmemoKey = -not [string]::IsNullOrWhiteSpace($env:XMEMO_KEY)
    hasAgentInstanceId = -not [string]::IsNullOrWhiteSpace($env:XMEMO_AGENT_INSTANCE_ID)
    endpointReachable = $false
    statusCode = $null
    authChallenge = $null
}

try {
    $response = Invoke-WebRequest -Uri $McpUrl -Method Get
    $result.endpointReachable = $true
    $result.statusCode = [int]$response.StatusCode
    $result.authChallenge = $response.Headers["WWW-Authenticate"]
}
catch {
    $response = $_.Exception.Response
    if ($null -ne $response) {
        $result.endpointReachable = $true
        $result.statusCode = [int]$response.StatusCode
        $result.authChallenge = $response.Headers["WWW-Authenticate"]
    }
    else {
        $result.error = $_.Exception.Message
    }
}

$result | ConvertTo-Json -Depth 4


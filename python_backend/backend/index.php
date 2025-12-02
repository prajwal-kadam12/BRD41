<?php
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: GET, POST, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization");
header("Content-Type: application/json");

if ($_SERVER['REQUEST_METHOD'] == 'OPTIONS') {
    exit(0);
}

// Handle different API endpoints
$request_uri = $_SERVER['REQUEST_URI'];
$method = $_SERVER['REQUEST_METHOD'];

// Remove query string
$path = parse_url($request_uri, PHP_URL_PATH);

// API routing
if (strpos($path, '/api/python-transcribe') !== false && $method == 'POST') {
    include_once 'api/python_transcribe.php';
} elseif (strpos($path, '/api/python-health') !== false && $method == 'GET') {
    include_once 'api/python_health.php';
} else {
    echo json_encode(["error" => "Endpoint not found"]);
    http_response_code(404);
}
?>
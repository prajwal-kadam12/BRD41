<?php
// api/python_health.php

function checkPythonServer() {
    $ch = curl_init('http://localhost:5001/health');
    
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_TIMEOUT, 10);
    
    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    
    curl_close($ch);
    
    if ($httpCode === 200) {
        echo $response;
    } else {
        echo json_encode([
            "status" => "offline",
            "error" => "Python server not running on port 5001",
            "code" => $httpCode
        ]);
    }
}

checkPythonServer();
?>
<?php
// api/python_transcribe.php

function handleFileUpload() {
    if (!isset($_FILES['audio']) || $_FILES['audio']['error'] !== UPLOAD_ERR_OK) {
        return json_encode([
            "success" => false,
            "error" => "No audio file uploaded or upload error"
        ]);
    }

    $audioFile = $_FILES['audio'];
    $language = $_POST['language'] ?? 'hi';
    
    // Validate language
    $validLanguages = ['hi', 'mr', 'ta', 'te', 'gu', 'bn', 'kn', 'ml', 'en'];
    if (!in_array($language, $validLanguages)) {
        $language = 'hi'; // Default to Hindi
    }
    
    // Prepare file for Python server
    $tempFile = tempnam(sys_get_temp_dir(), 'audio_') . '.webm';
    move_uploaded_file($audioFile['tmp_name'], $tempFile);
    
    // Prepare CURL request to Python server
    $ch = curl_init('http://localhost:5001/transcribe');
    
    $postData = [
        'audio' => new CURLFile($tempFile, $audioFile['type'], $audioFile['name']),
        'language' => $language
    ];
    
    curl_setopt($ch, CURLOPT_POST, true);
    curl_setopt($ch, CURLOPT_POSTFIELDS, $postData);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_TIMEOUT, 300); // 5 minutes timeout for long audio
    
    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $error = curl_error($ch);
    
    curl_close($ch);
    
    // Clean up temp file
    unlink($tempFile);
    
    if ($error) {
        return json_encode([
            "success" => false,
            "error" => "Python server connection failed: " . $error
        ]);
    }
    
    if ($httpCode !== 200) {
        return json_encode([
            "success" => false,
            "error" => "Transcription failed with code: " . $httpCode,
            "response" => $response
        ]);
    }
    
    // Return Python server response
    echo $response;
}

handleFileUpload();
?>
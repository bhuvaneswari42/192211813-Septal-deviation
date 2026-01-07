@echo off
echo ====================================================
echo    MySQL Database Setup for MySeptalDeviation
echo ====================================================
echo.
echo This script will create the database and tables in MySQL
echo.
echo PREREQUISITES:
echo 1. XAMPP MySQL must be running
echo 2. Open XAMPP Control Panel and START MySQL
echo.
pause

echo.
echo Creating database and tables...
echo.

mysql -u root -e "SOURCE create_mysql_tables.sql"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ====================================================
    echo    SUCCESS! Database created
    echo ====================================================
    echo.
    echo Database: septal_deviation
    echo Tables: user, scan, analysisresult
    echo.
    echo You can view the database in phpMyAdmin:
    echo http://localhost/phpmyadmin
    echo.
) else (
    echo.
    echo ====================================================
    echo    ERROR! Could not create database
    echo ====================================================
    echo.
    echo Please check:
    echo 1. Is MySQL running in XAMPP?
    echo 2. Is the mysql command in your PATH?
    echo.
    echo Alternative: Copy the SQL from create_mysql_tables.sql
    echo and paste it in phpMyAdmin SQL tab
    echo.
)

pause

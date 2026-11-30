pipeline {
    agent any

    tools {
        // Herramientas instaladas desde "Global Tool Configuration"
        sonar 'SonarQubeScanner'
        dependencyCheck 'DependencyCheck'
    }

    environment {
        IMAGE      = 'devsecops-app'
        APP_NAME   = 'devsecops-app'
        APP_PORT   = '5000'
        SONAR_HOST = 'http://172.17.0.1:9000'
    }

    stages {

        stage('Build') {
            steps {
                echo '== Construyendo la imagen Docker de la aplicacion =='
                sh 'docker --version'
                sh 'docker build -t $IMAGE:$BUILD_NUMBER -t $IMAGE:latest .'
            }
        }

        stage('Test') {
            steps {
                echo '== Ejecutando pruebas unitarias con pytest =='
                sh 'docker run --rm $IMAGE:latest pytest -v tests/'
            }
        }

        stage('Analyze') {
            steps {
                echo '== Analisis estatico de calidad y seguridad con SonarQube =='
                withSonarQubeEnv('SonarQube') {
                    sh 'sonar-scanner -Dsonar.projectBaseDir=. -Dsonar.host.url=$SONAR_HOST'
                }
            }
        }

        stage('Security Test') {
            steps {
                echo '== Pruebas de seguridad: OWASP Dependency-Check + OWASP ZAP =='
                sh '''
                    mkdir -p reports zap-reports
                    docker rm -f sec-app >/dev/null 2>&1 || true
                    docker run -d --name sec-app -p 5000:5000 $IMAGE:latest
                    sleep 10

                    echo "--- OWASP Dependency-Check ---"
                    docker run --rm \
                        -v "$WORKSPACE":/src \
                        -v "$WORKSPACE/reports":/report \
                        -v /home/kali/dc-data:/usr/share/dependency-check/data \
                        owasp/dependency-check:latest \
                        --scan /src \
                        --project devsecops-pruebas-automatizadas \
                        --format HTML --format JSON \
                        --out /report \
                        --failOnCVSS 11

                    echo "--- OWASP ZAP (baseline scan) ---"
                    docker run --rm \
                        -v "$WORKSPACE/zap-reports":/zap/wrk:rw \
                        -t zaproxy/zap-stable \
                        zap-baseline.py -t http://172.17.0.1:5000 \
                        -r zap-report.html -J zap-report.json -I

                    docker rm -f sec-app >/dev/null 2>&1 || true
                '''
            }
        }

        stage('Deploy') {
            steps {
                echo '== Desplegando la aplicacion en el entorno de pruebas =='
                sh 'docker rm -f $APP_NAME >/dev/null 2>&1 || true'
                sh 'docker run -d --name $APP_NAME -p $APP_PORT:5000 --restart unless-stopped $IMAGE:latest'
                sh 'sleep 5 && curl -s -o /dev/null -w "HTTP %{http_code}\\n" http://172.17.0.1:5000/'
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**/*.html, reports/**/*.json, zap-reports/**/*',
                             allowEmptyArchive: true
        }
        success {
            echo 'Pipeline DevSecOps finalizado correctamente.'
        }
    }
}

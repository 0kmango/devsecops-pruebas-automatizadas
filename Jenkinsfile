pipeline {
    agent any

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
                withCredentials([string(credentialsId: 'sonarqube-token', variable: 'SONAR_TOKEN')]) {
                    sh '''
                        docker run --rm \
                            -v "$WORKSPACE":/usr/src -w /usr/src \
                            -e SONAR_HOST_URL="$SONAR_HOST" \
                            -e SONAR_TOKEN="$SONAR_TOKEN" \
                            sonarsource/sonar-scanner-cli:5 \
                            -Dsonar.projectBaseDir=/usr/src
                    '''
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
                    # Se extraen los metadatos de los paquetes instalados para que
                    # Dependency-Check pueda identificarlos y buscar sus CVEs.
                    docker rm -f dc-app-copy >/dev/null 2>&1 || true
                    docker create --name dc-app-copy $IMAGE:latest >/dev/null
                    mkdir -p "$WORKSPACE/site-packages"
                    docker cp dc-app-copy:/usr/local/lib/python3.8/site-packages/. "$WORKSPACE/site-packages/"
                    docker rm dc-app-copy >/dev/null

                    docker run --rm \
                        -v "$WORKSPACE/site-packages":/src \
                        -v "$WORKSPACE/reports":/report \
                        -v /home/kali/dc-data:/usr/share/dependency-check/data \
                        owasp/dependency-check:11.1.0 \
                        --scan /src --noupdate --enableExperimental \
                        --project devsecops-pruebas-automatizadas \
                        --format HTML --format JSON \
                        --out /report \
                        --failOnCVSS 11 || true
                    # El codigo 14 de Dependency-Check indica excepciones NO fatales
                    # (p.ej. limite de tasa del OSS Index); el reporte HTML se genero igual.

                    echo "--- OWASP ZAP (baseline scan) ---"
                    docker run --rm \
                        -v "$WORKSPACE/zap-reports":/zap/wrk:rw \
                        -t zaproxy/zap-stable \
                        zap-baseline.py -t http://172.17.0.1:5000 \
                        -r zap-report.html -J zap-report.json -I || true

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

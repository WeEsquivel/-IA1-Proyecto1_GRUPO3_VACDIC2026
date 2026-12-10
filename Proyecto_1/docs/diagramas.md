# Diagramas

## Flujo de la consulta

Muestra el recorrido del usuario por un caso clínico y en qué momentos se consulta al motor de Prolog. El usuario lee el caso, interroga, examina y decide si ya tiene información suficiente. Después elige una enfermedad candidata, el sistema la compara con el diagnóstico probable que calculan las reglas y se muestra el informe final con tratamiento, medicamentos descartados y reglas aplicadas. Al final se puede reiniciar el caso.

![Flujo de la consulta](Imgs/Diagramas/flujo-consulta.png)

## Arquitectura

Muestra cómo se despliega la aplicación. El navegador habla con la interfaz y el backend FastAPI dentro de un contenedor Docker, que corre en una máquina virtual en AWS. El backend usa el servicio de integración con PySwip para consultar a SWI-Prolog, que carga la base de conocimiento en archivos .pl. La pantalla de administración edita esos archivos.

![Arquitectura del sistema](Imgs/Diagramas/arquitectura.png)

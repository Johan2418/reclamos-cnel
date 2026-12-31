# Informe de calidad de los datos

Generado por `src/limpiar.py`. No lo edites a mano.

- Registros leídos: 2.672.628
- Trámites repetidos entre archivos: 43
- Descartados por no tener unidad de negocio: 9
- **Reclamos finales: 2.672.576**
- Periodo: 2021-07 a 2026-09

## Meses con problemas

| Mes | Calidad | Reclamos | Motivo |
|---|---|---|---|
| 2023-01 | sin datos | 0 | CNEL EP no publicó este trimestre de reclamos en el portal. |
| 2023-02 | sin datos | 0 | CNEL EP no publicó este trimestre de reclamos en el portal. |
| 2023-03 | sin datos | 0 | CNEL EP no publicó este trimestre de reclamos en el portal. |
| 2024-12 | parcial | 26.361 | El archivo se creó el 18-dic-2024, antes de cerrar el mes. |
| 2025-12 | sospechoso | 10.239 | Baja brusca sin explicación en los metadatos (creado el 20-ene-2026). |
| 2026-01 | sin datos | 0 | CNEL EP no publicó este trimestre de reclamos en el portal. |
| 2026-02 | sin datos | 0 | CNEL EP no publicó este trimestre de reclamos en el portal. |
| 2026-03 | sin datos | 0 | CNEL EP no publicó este trimestre de reclamos en el portal. |
| 2026-09 | parcial | 9.121 | El archivo se creó el 7-sep-2026, al inicio del mes. |

## Unidades con registros incompletos

- **BOL, 2021-07 a 2024-06:** Casi sin reclamos registrados; el registro es regular desde 2024-07.
- **LRS, 2024-04 a 2024-06:** No hay ningún reclamo técnico registrado en estos meses.

Desde 2026-04 cambian los códigos de trámite y las clasificaciones. Para comparar con años anteriores usa la columna `familia`, no `clasificacion`.

## Clientes por unidad

Meses estimados por interpolación: 2021-07, 2021-08, 2022-12, 2023-06, 2024-10, 2024-11, 2025-08, 2025-10, 2025-11, 2026-02, 2026-08, 2026-09.

- `b4ba2a8a_cnel-ep._facturacionventaenergiamwhydolares_2025ene.csv`: su contenido es de 2026-01; se usó ese mes.
- `cnel-ep._facturacionventaenergiamwhydolares_2025ago.csv`: su contenido es de 2025-09; se usó ese mes.
- `cnel-ep._facturacionventaenergiamwhydolares_2025feb.csv`: 2025-02 descartado, trae decimales en los clientes.
- `cnelep_facturacion_2022diciembre.ods`: su contenido es de 2022-11; se usó ese mes.
- 2024-02 GLR: 0 clientes frente a unos 366,997 habituales; se estimó.
- 2024-03 LRS: 0 clientes frente a unos 148,110 habituales; se estimó.
- 2024-07 MAN: 0 clientes frente a unos 354,559 habituales; se estimó.
- 2024-09 SUC: 0 clientes frente a unos 111,076 habituales; se estimó.
- **2024-01 STE: cambio de nivel de -25% que se mantiene.** Es posible que se hayan reasignado clientes a otra unidad; las tasas de antes y después no son comparables.

## Archivos de reclamos leídos

| Archivo | Registros | Meses |
|---|---|---|
| cnel-ep._reclamos_2024dic.csv | 114.096 | 2024-10, 2024-11, 2024-12 |
| cnel-ep._reclamos_2024jun.csv | 155.420 | 2024-04, 2024-05, 2024-06 |
| cnel-ep._reclamos_2024sep.csv | 127.853 | 2024-07, 2024-08, 2024-09 |
| cnel-ep._reclamos_2025jun.csv | 156.937 | 2025-04, 2025-05, 2025-06 |
| cnel-ep._reclamos_2025mar.csv | 161.350 | 2025-01, 2025-02, 2025-03 |
| cnelep_reclamos_2021diciembre.ods | 125.838 | 2021-10, 2021-11, 2021-12 |
| cnelep_reclamos_2021septiembre.csv | 143.113 | 2021-07, 2021-08, 2021-09 |
| cnelep_reclamos_2022diciembre.ods | 136.325 | 2022-10, 2022-11, 2022-12 |
| cnelep_reclamos_2022junio.ods | 152.562 | 2022-04, 2022-05, 2022-06 |
| cnelep_reclamos_2022marzo.ods | 162.582 | 2022-01, 2022-02, 2022-03 |
| cnelep_reclamos_2022septiembre.ods | 137.079 | 2022-07, 2022-08, 2022-09 |
| cnelep_reclamos_2023diciembre.csv | 141.522 | 2023-10, 2023-11, 2023-12 |
| cnelep_reclamos_2023junio.csv | 187.146 | 2023-04, 2023-05, 2023-06 |
| cnelep_reclamos_2023septiembre.csv | 146.960 | 2023-07, 2023-08, 2023-09 |
| cnelep_reclamos_2024eneromarzo.csv | 195.133 | 2024-01, 2024-02, 2024-03 |
| cnelep_reclamos_2025dic.csv | 88.165 | 2025-10, 2025-11, 2025-12 |
| cnelep_reclamos_2025jsep.csv | 125.240 | 2025-07, 2025-08, 2025-09 |
| cnelep_reclamos_2026jun.csv | 127.532 | 2026-04, 2026-05, 2026-06 |
| cnelep_reclamos_2026sept.csv | 87.775 | 2026-07, 2026-08, 2026-09 |

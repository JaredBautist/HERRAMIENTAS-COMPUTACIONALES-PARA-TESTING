Feature: Gestión de inventario con API Flask
  Como responsable de calidad
  Quiero validar el comportamiento funcional de la API de inventario
  Para asegurar que los flujos críticos se mantienen estables

  Scenario: Crear un producto exitosamente
    Given el inventario esta vacio
    When creo un producto con nombre "Teclado" precio 120000 y stock 5
    Then la respuesta tiene codigo 201
    And la respuesta contiene el producto "Teclado" con stock 5

  Scenario: Rechazar producto con datos invalidos
    Given el inventario esta vacio
    When intento crear un producto sin precio
    Then la respuesta tiene codigo 400
    And el mensaje de error contiene "precio"

  Scenario: Actualizar stock de un producto existente
    Given existe un producto "Tablet" con precio 1500000 y stock 2
    When actualizo el stock del producto "Tablet" a 6
    Then la respuesta tiene codigo 200
    And el producto "Tablet" tiene stock 6

  Scenario: Eliminar un producto existente
    Given existe un producto "Impresora" con precio 600000 y stock 1
    When elimino el producto "Impresora"
    Then la respuesta tiene codigo 200
    And el producto "Impresora" no existe en el inventario

  Scenario: Listar productos con paginacion
    Given existen 12 productos en inventario
    When solicito la lista de productos con pagina 1 y limite 10
    Then la respuesta tiene codigo 200
    And el inventario contiene 10 productos
    And la paginacion indica 2 paginas en total

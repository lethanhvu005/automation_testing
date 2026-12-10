Feature: Search a product and retain its price in a private cart
  Goal: verify the catalogue-to-cart journey.
  Precondition: a new API-registered customer and seeded products.
  Expected: search identity, quantity and monetary totals remain consistent.

  Scenario Outline: Search product and retain quantity and prices in cart
    Given a private API-registered customer opens the catalogue
    When the customer searches the catalogue for "<keyword>"
    And opens an available matching product
    And adds <quantity> units of that product to the cart
    Then the private cart contains only that product with <quantity> units and matching prices

    Examples:
      | keyword | quantity |
      | pliers  | 1        |
      | hammer  | 2        |

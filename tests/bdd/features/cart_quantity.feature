Feature: Cart quantity and monetary totals
  Scenario Outline: Changing quantity recalculates the line and cart total
    Given a private cart with one available product
    When the customer changes its quantity to <quantity>
    Then its quantity is <quantity> and both totals equal unit price times quantity

    Examples:
      | quantity |
      | 2        |
      | 3        |

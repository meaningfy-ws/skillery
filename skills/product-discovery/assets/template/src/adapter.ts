/** The operations of `P` whose implementation in `A` drops a parameter: TypeScript alone accepts them. */
type Dropped<P, A extends P> = {
  [K in keyof P]: P[K] extends (...a: infer X) => unknown
    ? A[K] extends (...a: infer Y) => unknown
      ? Required<X>['length'] extends Required<Y>['length'] ? never : K
      : K
    : never
}[keyof P]

export const adapter = <P>() =>
  <A extends P>(operations: A, ...dropped: [Dropped<P, A>] extends [never] ? [] : [Dropped<P, A>]): P => {
    void dropped
    return operations
  }

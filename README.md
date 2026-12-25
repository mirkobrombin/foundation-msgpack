# msgpack

MessagePack for Foundation programs that read and write it.

- `Parse` reads bytes that hold one value, and `ParseFirst` the value that they start with, for
  streams of them. An error tells at which byte it is. Values nest 200 deep at most.
- `Root`, `Field`, `FieldAt`, `Item`, `Each` and `EachField` walk the values, and `Kind` and `Len`
  describe them. `FieldAt` finds a value under a number.
- `AsInteger`, `AsUnsigned`, `AsFloat`, `AsBool`, `AsText`, `AsBytes`, `AsExtension` and `AsTime` return
  what a value holds, and `Raw` the bytes it is written with.
- `NewWriter` writes a value step by step: `StartMap`, `StartList`, `End`, `Integer`, `Text`, `Bytes`,
  `Float`, `Extension`, `Time` and so on. No counts are needed, and everything is as short as it
  can be.

A text that is not UTF-8 is an error, and so is a key that is there twice in a map.

## Use

```
dependency msgpack ^0.1.0 registry foundation
```

```foundation
import msgpack
import octets

fn request(method String, id i64) Result<octets.Octets, String> {
    var out = msgpack.NewWriter()
    out.StartMap()
    out.Text("method")
    out.Text(method)
    out.Text("id")
    out.Integer(id)
    out.End()
    out.Finish()
}

fn methodOf(data octets.Octets) Option<String> {
    const document = msgpack.Parse(data) else {
        return .None
    }
    const method = document.Field(document.Root(), "method") else {
        return .None
    }
    document.AsText(method)
}
```

The tests read every value of
[msgpack-test-suite](https://github.com/kawanet/msgpack-test-suite) in all its forms, and random ones
that the Python library wrote. `gen/main.py` makes them.

## License

MIT OR Apache-2.0. The test values are from msgpack-test-suite, under the MIT license.

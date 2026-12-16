// kwatantre-sign: sign Kwatantre sentences with a post-quantum key (ML-DSA-65) that lives in this Mac's Secure Enclave.
// Every signature needs a fingerprint enrolled on this Mac. The key cannot be copied off the chip.
// Anyone whose finger is enrolled can sign. A proof cannot show that Touch ID was used, or who thought of the words.
// Build:  swiftc -O kwatantre-sign.swift -o kwatantre-sign      Needs macOS 26 or later with Touch ID.
import AppKit
import CryptoKit
import Foundation
import LocalAuthentication
func die(_ m:String)->Never{FileHandle.standardError.write((m+"\n").data(using:.utf8)!);exit(1)}
guard #available(macOS 26.0,*) else{die("This needs macOS 26 or later.")}
func hex<D:Sequence>(_ d:D)->String where D.Element==UInt8{d.map{String(format:"%02x",$0)}.joined()}
@available(macOS 26.0,*) func keyId(_ k:String)->String{hex(SHA3_256.hash(data:Data(("kwatantre-key/1|"+k).utf8)))}
@available(macOS 26.0,*) func linkId(_ b:String,_ s:String)->String{hex(SHA3_256.hash(data:Data("kwatantre-link/1|\(b.utf16.count)|\(b)|\(s)".utf8)))}
func q(_ s:String)->String{"\""+s.replacingOccurrences(of:"\\",with:"\\\\").replacingOccurrences(of:"\"",with:"\\\"")+"\""}   // control characters are refused below
func clean(_ s:String)->Bool{s==s.precomposedStringWithCanonicalMapping && !s.unicodeScalars.contains{[.control,.format,.privateUse,.unassigned,.lineSeparator,.paragraphSeparator,.surrogate].contains($0.properties.generalCategory)}}
let dir=FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(".kwatantre"),file=dir.appendingPathComponent("key")
@available(macOS 26.0,*) func load(_ c:LAContext)->SecureEnclave.MLDSA65.PrivateKey{
  #if TESTING
  return try! SecureEnclave.MLDSA65.PrivateKey()
  #else
  guard let d=try? Data(contentsOf:file) else{die("No key yet. Run: kwatantre-sign new")}
  do{return try .init(dataRepresentation:d,authenticationContext:c)}catch{die("This key no longer works on this Mac. If a fingerprint was added or removed, that is on purpose: make a new key and show it to people again.")}
  #endif
}
let args=CommandLine.arguments,cmd=args.count>1 ? args[1]:""
switch cmd{
case "new":
  if FileManager.default.fileExists(atPath:file.path){die("There is already a key in \(file.path). Move it away first if you really want a new one.")}
  guard SecureEnclave.isAvailable,let ac=SecAccessControlCreateWithFlags(nil,kSecAttrAccessibleWhenUnlockedThisDeviceOnly,[.privateKeyUsage,.biometryCurrentSet],nil) else{die("No Secure Enclave or no fingerprint set up.")}
  do{let k=try SecureEnclave.MLDSA65.PrivateKey(accessControl:ac);try FileManager.default.createDirectory(at:dir,withIntermediateDirectories:true,attributes:[.posixPermissions:0o700]);try k.dataRepresentation.write(to:file,options:.withoutOverwriting);try FileManager.default.setAttributes([.posixPermissions:0o600],ofItemAtPath:file.path);print("New key made. Run: kwatantre-sign card")}catch{die("Could not make a key: \(error.localizedDescription)")}
case "card":
  let k=load(LAContext()).publicKey.rawRepresentation.base64EncodedString(),c="{\"kwatantre\":\"card\",\"role\":\"person\",\"key\":\(q(k))}"
  NSPasteboard.general.clearContents();NSPasteboard.general.setString(c,forType:.string);print("Your key card is on the clipboard. Full fingerprint:\n\(keyId(k))")
case "sign":
  let input=args.count>2 ? (try? String(contentsOfFile:args[2],encoding:.utf8)):NSPasteboard.general.string(forType:.string)
  guard let t=input,let o=try? JSONSerialization.jsonObject(with:Data(t.utf8)) as? [String:Any],o["kwatantre"] as? String=="request",let kind=o["kind"] as? String,let say=o["say"] as? String,let en=o["en"] as? String,let to=o["to"] as? String,let exp=o["exp"] as? String,let chain=o["chain"] as? [[String:String]] else{die("Copy a signing request from the Kwatantre page first.")}
  guard ["claim","retell","question","answer"].contains(kind),[say,en,to,exp].allSatisfy(clean),!say.isEmpty,chain.allSatisfy({$0["body"] != nil && $0["sig"] != nil}) else{die("Refused: the request has a wrong shape or hidden characters.")}
  let first=say.split(separator:" ").first.map(String.init) ?? ""
  if ["an","en","in","on","un","ën","án","én","ín","ón","ún","ến"].contains(first){die("Refused: that opens with a machine's vowel, and this key belongs to a person.")}
  print("\nYou are about to sign, as a \(kind):\n\n   Kwatantre:   \(say)\n   English: \(en)\n   For:     \(to=="all" ? "anyone":to)")
  if let l=chain.last,let a=try? JSONSerialization.jsonObject(with:Data(l["body"]!.utf8)) as? [String],a.count==13{print("   Follows: \(a[10])  (\(a[11]))")}
  print("\nRead it here. The English is not checked against the Kwatantre.\n")
  let c=LAContext();c.localizedReason="sign: \(say) (\(en))";c.localizedFallbackTitle=""
  let k=load(c),pub=k.publicKey.rawRepresentation.base64EncodedString(),f=ISO8601DateFormatter();f.timeZone=TimeZone(identifier:"UTC")
  var n=[UInt8](repeating:0,count:16);guard SecRandomCopyBytes(kSecRandomDefault,16,&n)==errSecSuccess else{die("No random numbers available.")}
  let prev=chain.last.map{linkId($0["body"]!,$0["sig"]!)} ?? ""
  let body="["+["1","ML-DSA-65",kind,"person","device",pub,to,f.string(from:Date()),exp,hex(n),say,en,prev].map(q).joined(separator:",")+"]"
  do{let s=try k.signature(for:Data(body.utf8),context:Data("kwatantre-proof/1/device".utf8)).base64EncodedString()
    let out="["+(chain+[["body":body,"sig":s]]).map{"{\"body\":\(q($0["body"]!)),\"sig\":\(q($0["sig"]!))}"}.joined(separator:",")+"]"
    if args.count>3{try out.write(toFile:args[3],atomically:true,encoding:.utf8)}else{NSPasteboard.general.clearContents();NSPasteboard.general.setString(out,forType:.string)}
    print(args.count>3 ? "Signed.":"Signed. The proof is on the clipboard. Paste it into the Kwatantre page to check it.")}catch{die("Not signed: \(error.localizedDescription)")}
default:print("kwatantre-sign new    make a key in this Mac's security chip, locked to your fingerprint\nkwatantre-sign card   copy your public key card, to give to people you meet\nkwatantre-sign sign   sign the request on the clipboard")}
